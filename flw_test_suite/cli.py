import argparse
import json
from pathlib import Path
from datetime import datetime

import yaml

from core.client import APIClient
from core.normalizer import normalize
from core.comparator import compare_responses
from core.reporter import save_report
from core.validator import validate_required_params
from core.expander import expand_endpoint_cases


def run_drift_check(
    environments=("test", "staging", "production"),
    endpoints_path="config/endpoints.yml",
    config_path="config/environments.yml",
    output_dir="reports",
):
    client = APIClient(config_path=config_path)

    with open(endpoints_path) as f:
        endpoints = yaml.safe_load(f)

    results = {}

    for name, ep in endpoints.items():
        print(f"🔍 Testing endpoint: {name}")
        cases = expand_endpoint_cases(name, ep)

        case_results = {}
        for case in cases:
            case_name = case["name"]
            params = case.get("params", {})
            query = case.get("query", {})

            validate_required_params(case_name, ep, provided_params=params)

            responses = {}
            statuses = {}
            errors = {}
            for env in environments:
                try:
                    resp = client.call(env, ep, params=params, query=query, case_name=case_name)
                    responses[env] = normalize(resp, ep.get("normalize_fields", []))
                    statuses[env] = 200
                    errors[env] = None
                except Exception as e:
                    # Capture any error and continue reporting
                    status = getattr(getattr(e, 'response', None), 'status_code', None)
                    statuses[env] = status
                    detail = None
                    try:
                        if getattr(e, 'response', None) is not None:
                            detail = e.response.json()
                    except Exception:
                        detail = str(e)
                    errors[env] = detail or str(e)
                    responses[env] = None

            diffs = {}
            ordered_envs = list(environments)
            for i in range(len(ordered_envs) - 1):
                a = ordered_envs[i]
                b = ordered_envs[i + 1]
                if responses.get(a) is not None and responses.get(b) is not None:
                    diffs[f"{a}_vs_{b}"] = compare_responses(responses[a], responses[b])
                else:
                    diffs[f"{a}_vs_{b}"] = {
                        "unavailable": {
                            a: {"status": statuses.get(a), "error": errors.get(a)},
                            b: {"status": statuses.get(b), "error": errors.get(b)},
                        }
                    }

            case_results[case_name] = {
                "responses": {
                    env: {
                        "status": statuses.get(env),
                        "ok": responses.get(env) is not None,
                        "error": errors.get(env),
                        "data": responses.get(env),
                    }
                    for env in ordered_envs
                },
                "diffs": diffs,
            }

        results[name] = case_results

    save_report(results, output_dir=output_dir)


def main():
    parser = argparse.ArgumentParser(
        prog="flw-test-suite",
        description="Run Flutterwave API drift checks across environments.",
    )
    parser.add_argument(
        "--environments",
        nargs="+",
        default=["test", "staging", "production"],
        help="Space-separated list of environments to compare (order matters)",
    )
    parser.add_argument(
        "--endpoints",
        default="config/endpoints.yml",
        help="Path to endpoints configuration YAML",
    )
    parser.add_argument(
        "--config",
        default="config/environments.yml",
        help="Path to environments configuration YAML",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Directory to write the drift report JSON",
    )

    args = parser.parse_args()

    run_drift_check(
        environments=tuple(args.environments),
        endpoints_path=args.endpoints,
        config_path=args.config,
        output_dir=args.output_dir,
    )
