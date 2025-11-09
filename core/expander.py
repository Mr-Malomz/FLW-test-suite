from typing import Dict, List, Any


def _merge_dicts(*dicts):
    result = {}
    for d in dicts:
        if d:
            result.update(d)
    return result


def expand_endpoint_cases(endpoint_name: str, ep: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Expand an endpoint config into concrete cases.

    Returns a list of dicts with shape:
    { name: str, params: dict, query: dict }
    """
    base_params = ep.get("base_params", {})
    default_query = ep.get("query", {})

    cases = []

    # 1) Explicit cases take precedence
    if "cases" in ep and ep["cases"]:
        for case in ep["cases"]:
            case_name = case.get("name") or endpoint_name
            params = _merge_dicts(base_params, case.get("params", {}))
            query = _merge_dicts(default_query, case.get("query", {}))
            cases.append({"name": case_name, "params": params, "query": query})
        return cases

    # 2) Matrix by countries and networks
    if "countries" in ep and ep["countries"]:
        for country in ep["countries"]:
            code = country.get("code")
            currency = country.get("currency")
            networks = country.get("networks", [])
            overrides = country.get("overrides", {})  # Optional per-country body overrides

            for network in networks:
                case_name = f"{endpoint_name}_{code}_{network}"
                params = _merge_dicts(
                    base_params,
                    {"country": code, "currency": currency, "network": network},
                    overrides,
                )
                cases.append({"name": case_name, "params": params, "query": dict(default_query)})
        return cases

    # 3) Single request (no expansion)
    params = ep.get("params", {})
    cases.append({"name": endpoint_name, "params": params, "query": dict(default_query)})
    return cases

