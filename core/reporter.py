import json
from datetime import datetime
from pathlib import Path

def save_report(results, output_dir="reports"):
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"{output_dir}/drift_report_{timestamp}.json"
    def _default(o):
        try:
            import collections.abc as cabc
        except Exception:
            cabc = None
        if isinstance(o, set):
            return list(o)
        # Fallback: string representation
        return str(o)

    with open(path, "w") as f:
        json.dump(results, f, indent=2, default=_default)
    print(f"✅ Drift report saved at {path}")
