import yaml
from core.client import APIClient
from core.normalizer import normalize
from core.comparator import compare_responses
from core.reporter import save_report
from core.validator import validate_required_params
from core.expander import expand_endpoint_cases
import requests
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_environment_drift():
    client = APIClient()
    with open("config/endpoints.yml") as f:
        endpoints = yaml.safe_load(f)

    results = {}

    for name, ep in endpoints.items():
        print(f"🔍 Testing endpoint: {name}")

        # Expand endpoint into concrete cases
        cases = expand_endpoint_cases(name, ep)
        results[name] = {}

        for case in cases:
            case_name = case["name"]
            params = case.get("params", {})
            query = case.get("query", {})

            # Validate required params per case
            validate_required_params(case_name, ep, provided_params=params)

            all_envs = ["test", "staging", "production"]

            responses = {}
            statuses = {}
            errors = {}
            for env in all_envs:
                try:
                    resp = client.call(env, ep, params=params, query=query, case_name=case_name)
                    responses[env] = normalize(resp, ep.get("normalize_fields", []))
                    statuses[env] = 200
                    errors[env] = None
                except requests.HTTPError as http_err:
                    # Capture error details and continue
                    status = getattr(http_err.response, "status_code", None)
                    statuses[env] = status
                    try:
                        errors[env] = http_err.response.json()
                    except Exception:
                        errors[env] = str(http_err)
                    responses[env] = None

            # Compare only pairs where both responses are available (status 2xx)
            diffs = {}
            for i in range(len(all_envs) - 1):
                a = all_envs[i]
                b = all_envs[i + 1]
                if responses.get(a) is not None and responses.get(b) is not None:
                    diffs[f"{a}_vs_{b}"] = compare_responses(responses[a], responses[b])
                else:
                    diffs[f"{a}_vs_{b}"] = {
                        "unavailable": {
                            a: {"status": statuses.get(a), "error": errors.get(a)},
                            b: {"status": statuses.get(b), "error": errors.get(b)},
                        }
                    }

            results[name][case_name] = {
                "responses": {
                    env: {
                        "status": statuses.get(env),
                        "ok": responses.get(env) is not None,
                        "error": errors.get(env),
                        # Do not dump full data to keep reports smaller; include when ok
                        "data": responses.get(env),
                    }
                    for env in all_envs
                },
                "diffs": diffs,
            }

    save_report(results)
