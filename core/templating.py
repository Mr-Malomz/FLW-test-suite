import re
import uuid
import time
from datetime import datetime


_RAND_RE = re.compile(r"\{rand(\d+)\}")


def _replace_tokens(s: str, context: dict) -> str:
    # Basic tokens
    replacements = {
        "{env}": context.get("env", ""),
        "{case}": context.get("case", ""),
        "{ts}": str(int(context.get("ts", time.time()))),
        "{ms}": str(int(context.get("ms", time.time() * 1000))),
        "{uuid}": context.get("uuid", uuid.uuid4().hex),
    }

    # Allow referencing params keys e.g., {country}, {network}
    for k, v in (context.get("params", {}) or {}).items():
        if isinstance(v, (str, int, float)):
            replacements[f"{{{k}}}"] = str(v)

    out = s
    for k, v in replacements.items():
        out = out.replace(k, v)

    # Random pattern {randN}
    def _rand_sub(m):
        n = int(m.group(1))
        # uuid hex is 32 chars; slice for quick randomness
        return uuid.uuid4().hex[: max(1, min(32, n))]

    out = _RAND_RE.sub(_rand_sub, out)
    return out


def apply_templates(value, context: dict):
    """Recursively apply templating to strings using context.

    Supports tokens: {env}, {case}, {ts}, {ms}, {uuid}, {randN}
    and {<param_key>} sourced from params.
    """
    if isinstance(value, str):
        return _replace_tokens(value, context)
    if isinstance(value, list):
        return [apply_templates(v, context) for v in value]
    if isinstance(value, dict):
        return {k: apply_templates(v, context) for k, v in value.items()}
    return value

