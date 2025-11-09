from deepdiff import DeepDiff

def compare_responses(base_resp, target_resp):
    """Compares two API responses and returns structured diff info."""
    diff = DeepDiff(base_resp, target_resp, ignore_order=True, significant_digits=6)
    return diff.to_dict() if diff else {}
