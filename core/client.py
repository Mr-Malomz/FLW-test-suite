import os
import time
import requests
import yaml
from core.secrets_loader import get_env_secrets
from core.templating import apply_templates

class APIClient:
    def __init__(self, config_path="config/environments.yml"):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)

    def call(self, env, endpoint_conf, params=None, query=None, case_name=None):
        """Perform an API call.

        - params: request body (for non-GET) or used for path templating
        - query: query string parameters
        Backward-compatible with endpoint_conf['params'] and ['query'].
        """
        env_conf = self.config[env]
        secrets = get_env_secrets(env)

        path = endpoint_conf["path"]
        method = endpoint_conf.get("method", "GET").upper()

        # Defaults for backward compatibility
        if params is None:
            params = endpoint_conf.get("params", {})
        if query is None:
            query = endpoint_conf.get("query", {})

        # Replace path placeholders like /products/{id} using both params and query
        combined_for_path = {}
        combined_for_path.update(query or {})
        combined_for_path.update(params or {})
        for key, value in combined_for_path.items():
            if f"{{{key}}}" in path:
                path = path.replace(f"{{{key}}}", str(value))

        url = f"{env_conf['base_url']}{path}"

        token = secrets.get("api_key") or secrets.get("secret_key")
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "accept": "application/json",
        }

        if (os.getenv("FLW_DEBUG") or "").lower() in ("1", "true", "yes"):
            # Late import to avoid top-level dependency
            from core.secrets_loader import _mask  # type: ignore
            print(
                f"[FLW_DEBUG] Request: env={env} method={method} url={url} "
                f"auth={_mask(token)} query_keys={[k for k in (query or {}).keys()]} "
                f"body_keys={[k for k in (params or {}).keys()]}"
            )

        # Apply templating for dynamic values like tx_ref
        context = {
            "env": env,
            "case": case_name or endpoint_conf.get("name") or "",
            "ts": int(time.time()),
            "ms": int(time.time() * 1000),
            "params": params,
        }
        params = apply_templates(params, context)
        query = apply_templates(query, context)

        if method == "GET":
            resp = requests.get(url, headers=headers, params=query, timeout=15)
        else:
            resp = requests.request(method, url, headers=headers, json=params, params=query, timeout=20)

        resp.raise_for_status()
        return resp.json()
