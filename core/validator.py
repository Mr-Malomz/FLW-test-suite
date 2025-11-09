def validate_required_params(endpoint_name, endpoint_conf, provided_params=None):
    """Validate that all required params are present in provided_params.

    Backward-compatible: if provided_params is None, falls back to
    endpoint_conf.get("params", {}).
    """
    required = set(endpoint_conf.get("required_params", []))
    provided_params = provided_params if provided_params is not None else endpoint_conf.get("params", {})
    provided = set((provided_params or {}).keys())

    missing = required - provided
    if missing:
        raise ValueError(
            f"Endpoint '{endpoint_name}' is missing required params: {', '.join(sorted(missing))}"
        )
