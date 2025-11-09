def normalize(data, fields_to_remove):
    """Recursively remove volatile fields from the response.

    Supports dotted paths like "customer.id" in fields_to_remove.
    """
    if not fields_to_remove:
        return data

    # Split fields into direct keys and nested dotted paths
    direct_keys = {f for f in fields_to_remove if "." not in f}
    nested_paths = [f.split(".") for f in fields_to_remove if "." in f]

    def _remove_nested(obj, paths):
        if not paths:
            return obj
        if isinstance(obj, dict):
            # Group paths by their first segment
            by_first = {}
            for p in paths:
                first, *rest = p
                by_first.setdefault(first, []).append(rest)

            new_obj = {}
            for k, v in obj.items():
                if k in direct_keys:
                    continue
                if k in by_first:
                    # If rest is empty for any path, drop this key; else, recurse
                    if any(len(rest) == 0 for rest in by_first[k]):
                        # Exactly matches k -> remove whole subtree
                        continue
                    # Recurse for remaining segments on matching paths
                    remaining = [rest for rest in by_first[k] if len(rest) > 0]
                    new_obj[k] = _remove_nested(v, remaining)
                else:
                    new_obj[k] = _remove_nested(v, [])
            return new_obj
        elif isinstance(obj, list):
            return [_remove_nested(i, paths) for i in obj]
        else:
            return obj

    return _remove_nested(data, nested_paths)
