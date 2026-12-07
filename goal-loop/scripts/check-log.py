#!/usr/bin/env python3
"""Deterministic validator for goal-loop experiments.jsonl logs."""

import argparse
import json
import sys
from pathlib import Path

REQUIRED_FIELDS = (
    "run_id",
    "generation",
    "model_id",
    "hypothesis",
    "status",
    "metric_total",
    "metric_breakdown",
    "raw_evidence_path",
)
VALID_STATUSES = {"win", "fail", "ablation", "dropped"}
VALID_FAILURE_PREFIXES = (
    "method_wrong:",
    "implementation_bug:",
    "high_variance:",
    "ceiling_hit:",
    "env_blocker:",
)


def validate_record(rec: dict, line_no: int) -> list[str]:
    errors: list[str] = []
    for field in REQUIRED_FIELDS:
        if field not in rec or rec[field] is None or rec[field] == "":
            errors.append(f"line {line_no}: missing or empty '{field}'")
    status = rec.get("status")
    if status not in VALID_STATUSES:
        errors.append(f"line {line_no}: invalid status {status!r} (expected {sorted(VALID_STATUSES)})")
    if not isinstance(rec.get("metric_breakdown"), dict) or not rec.get("metric_breakdown"):
        errors.append(f"line {line_no}: 'metric_breakdown' must be a non-empty object")
    if status in {"fail", "dropped"}:
        cause = str(rec.get("failure_cause") or "").strip()
        if len(cause) < 12 or not cause.startswith(VALID_FAILURE_PREFIXES):
            errors.append(
                f"line {line_no}: '{status}' run requires 'failure_cause' (>=12 chars) starting with one of {VALID_FAILURE_PREFIXES}"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate goal-loop experiments.jsonl")
    parser.add_argument("log_path", type=Path, help="Path to experiments.jsonl")
    parser.add_argument("--generation", type=int, default=None, help="Require at least one entry for this generation")
    args = parser.parse_args()

    if not args.log_path.exists():
        print(f"ERROR: log file not found: {args.log_path}", file=sys.stderr)
        return 1

    records = []
    errors = []
    seen_ids = set()

    for line_no, raw in enumerate(args.log_path.read_text().splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_no}: invalid JSON ({exc})")
            continue
        if not isinstance(rec, dict):
            errors.append(f"line {line_no}: expected JSON object")
            continue
        rid = rec.get("run_id")
        if rid in seen_ids:
            errors.append(f"line {line_no}: duplicate run_id {rid!r}")
        elif rid:
            seen_ids.add(rid)
        errors.extend(validate_record(rec, line_no))
        records.append(rec)

    if not records:
        errors.append("log file has zero experiment entries")

    if args.generation is not None:
        gen_recs = [r for r in records if r.get("generation") == args.generation]
        if not gen_recs:
            errors.append(f"no entries found for generation {args.generation}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    counts = {s: sum(1 for r in records if r.get("status") == s) for s in sorted(VALID_STATUSES)}
    print(f"OK: {len(records)} valid entries ({counts})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
