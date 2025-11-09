import argparse
import json
from pathlib import Path
from typing import Any, Dict


def _count_diffs(obj: Any) -> int:
    # Count leaf differences in a DeepDiff-like dict structure
    if obj is None:
        return 0
    if isinstance(obj, dict):
        # Treat 'unavailable' as non-diff info
        if "unavailable" in obj and len(obj) == 1:
            return 0
        total = 0
        for v in obj.values():
            total += _count_diffs(v)
        return total
    if isinstance(obj, list):
        return sum(_count_diffs(v) for v in obj)
    # Primitive
    return 1


def find_latest_report(reports_dir: str = "reports") -> Path:
    p = Path(reports_dir)
    if not p.exists():
        raise FileNotFoundError(f"Reports directory not found: {reports_dir}")
    candidates = sorted(p.glob("drift_report*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
    if not candidates:
        raise FileNotFoundError("No drift_report JSON files found in reports/")
    return candidates[0]


def summarize_report(path: Path) -> str:
    data = json.loads(path.read_text())
    lines = []
    lines.append(f"Report: {path}")

    # Totals
    total_endpoints = 0
    total_cases = 0
    total_env_calls = 0
    ok_calls = 0
    error_calls = 0
    total_pairs = 0
    comparable_pairs = 0
    pairs_ok = 0
    pairs_with_diffs = 0
    total_diffs = 0
    unavailable_pairs = 0

    for endpoint, cases in data.items():
        lines.append(f"\nEndpoint: {endpoint}")
        total_endpoints += 1
        for case_name, payload in cases.items():
            lines.append(f"  Case: {case_name}")
            total_cases += 1

            # Responses summary
            responses: Dict[str, Dict[str, Any]] = payload.get("responses", {})
            for env in ("test", "staging", "production"):
                r = responses.get(env) or {}
                status = r.get("status")
                ok = r.get("ok")
                err = r.get("error")
                total_env_calls += 1
                if ok:
                    lines.append(f"    - {env}: OK (200)")
                    ok_calls += 1
                else:
                    msg = err.get("message") if isinstance(err, dict) else (err or "")
                    lines.append(f"    - {env}: {status} {msg}")
                    error_calls += 1

            # Diffs summary
            diffs = payload.get("diffs", {})
            for pair, diff in diffs.items():
                total_pairs += 1
                if isinstance(diff, dict) and "unavailable" in diff:
                    lines.append(f"    - {pair}: unavailable (no comparable responses)")
                    unavailable_pairs += 1
                else:
                    n = _count_diffs(diff)
                    comparable_pairs += 1
                    total_diffs += n
                    if n == 0:
                        lines.append(f"    - {pair}: OK (no differences)")
                        pairs_ok += 1
                    else:
                        lines.append(f"    - {pair}: {n} differences")
                        pairs_with_diffs += 1

    # Totals line
    lines.insert(1, (
        f"Totals: endpoints={total_endpoints}, cases={total_cases}, "
        f"ok_calls={ok_calls}/{total_env_calls}, comparable_pairs={comparable_pairs}/{total_pairs}, "
        f"pairs_ok={pairs_ok}, pairs_with_diffs={pairs_with_diffs}, total_diffs={total_diffs}, "
        f"unavailable_pairs={unavailable_pairs}"
    ))

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Summarize a drift report JSON")
    parser.add_argument("--file", "-f", help="Path to drift_report_*.json; defaults to latest in reports/")
    args = parser.parse_args()

    path = Path(args.file) if args.file else find_latest_report()
    print(summarize_report(path))
