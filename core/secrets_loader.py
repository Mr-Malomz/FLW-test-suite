import os
from dotenv import load_dotenv

load_dotenv()


def _mask(value: str) -> str:
    if not value:
        return "<empty>"
    tail = value[-4:]
    return f"***{tail}"


def get_env_secrets(env):
    env_upper = env.upper()
    secrets = {
        "secret_key": os.getenv(f"{env_upper}_SECRET_KEY"),
        "public_key": os.getenv(f"{env_upper}_PUBLIC_KEY"),
        "encryption_key": os.getenv(f"{env_upper}_ENCRYPTION_KEY"),
        "api_key": os.getenv(f"{env_upper}_API_KEY"),
    }

    if (os.getenv("FLW_DEBUG") or "").lower() in ("1", "true", "yes"):
        print(
            f"[FLW_DEBUG] Secrets for {env_upper}: "
            f"API_KEY={_mask(secrets.get('api_key'))}, "
            f"SECRET_KEY={_mask(secrets.get('secret_key'))}, "
            f"PUBLIC_KEY={_mask(secrets.get('public_key'))}, "
            f"ENCRYPTION_KEY={_mask(secrets.get('encryption_key'))}"
        )

    return secrets
