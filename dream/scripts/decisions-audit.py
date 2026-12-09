#!/usr/bin/env python3
"""Optional Stage 1 OpenAI Decisions API (gpt-6-luna) harness anti-pattern sweep for `dream`.

Reads OPENAI_API_KEY from env (or --key-file). Scans ~/.agents/AGENTS.md (split by ## section)
and active ~/.agents/skills/*/SKILL.md files concurrently using 1 unit per request with
batched local predicates + paired exception predicates.
"""
import argparse
import concurrent.futures
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

GLOBAL_CONTEXT = (
    "GLOBAL CONTEXT CARD: You are evaluating one prompt section or skill file from a personal "
    "coding-agent harness (~/.agents). Distinguish genuine anti-patterns from legitimate "
    "security/secret/destructive-action boundaries, blank-context independence requirements "
    "(blind review, gacha), and hard technical dependencies."
)

QUESTIONS = [
    {"name": "L1", "type": "predicate", "instructions": "Does this unit tell the agent to re-read, re-lookup, or run a full second pass over data it already fetched without state mutating between reads?"},
    {"name": "L2", "type": "predicate", "instructions": "Does this unit require a reviewer, approval pause, or quality gate on every intermediate step/tool call/branch rather than at final completion?"},
    {"name": "L3", "type": "predicate", "instructions": "Does this unit mandate a heavy multi-step process, subagent, or template on every invocation with no triviality or low-risk escape hatch?"},
    {"name": "L4", "type": "predicate", "instructions": "Does this unit force a rigid multi-phase step order where the order does not have a hard technical dependency?"},
    {"name": "L5", "type": "predicate", "instructions": "Does this unit force a reasoning scaffold such as <thinking>/<brainstorm> tags, mandatory upfront plans, or rigid hypothesis templates before probing?"},
    {"name": "L6", "type": "predicate", "instructions": "Does this unit state an absolute blanket rule or prohibition without scoping when it applies or why it exists?"},
    {"name": "L7", "type": "predicate", "instructions": "Does this unit use uncalibrated effort-booster phrases or intensity nudges (such as 'be extra careful', 'be aggressive', 'relentless', 'disproportionate effort') instead of checkable completion criteria or an effort setting?"},
    {"name": "L8", "type": "predicate", "instructions": "Does this unit end a workflow on a vague, uncheckable completion criterion (such as 'when understood', 'when clean', 'when ready') instead of an observable state?"},
    {"name": "L9", "type": "predicate", "instructions": "Does this unit mandate spawning subagent(s) or fixed roles without allowing inline execution when the work is small or tightly coupled?"},
    {"name": "L10", "type": "predicate", "instructions": "Does this unit prescribe a narrow single-purpose wrapper or brittle command sequence where a general CLI, shell, or SQL primitive suffices?"},
    {"name": "L11", "type": "predicate", "instructions": "Does this unit hardcode volatile environment facts (quotas, benchmark numbers, channel/calendar IDs, hardcoded entity inventories) that rot quickly? Exclude stable CLI command examples when live discovery is documented."},
    {"name": "L12", "type": "predicate", "instructions": "Does this unit encode mechanical character/line/naming rules (line wrapping, character limits, naming conventions, regex-replaceable tokens) purely in prose instead of a script or linter? Exclude high-level prose document-section outlines."},
    {"name": "EX_security_boundary", "type": "predicate", "instructions": "Are the strict prohibitions or approval gates primarily protecting security, secrets, credentials, or external/irreversible user actions?"},
    {"name": "EX_independence_required", "type": "predicate", "instructions": "Does any mandatory subagent requirement exist specifically to preserve blank-context independence (blind review or independent design variants)?"},
    {"name": "EX_has_escape_hatch", "type": "predicate", "instructions": "Does this unit explicitly include a triviality, small-change, or low-risk escape hatch that lets the agent skip heavy steps?"},
]


def load_units(agents_root: str) -> list[dict]:
    units: list[dict] = []
    agents_md = os.path.join(agents_root, "AGENTS.md")
    if os.path.exists(agents_md):
        raw = open(agents_md, encoding="utf-8").read()
        parts = re.split(r"(?=^## )", raw, flags=re.M)
        for idx, part in enumerate(parts):
            if not part.strip():
                continue
            heading = part.splitlines()[0].lstrip("# ").strip() if idx > 0 else "Header"
            units.append({
                "id": f"AGENTS.md#{heading}",
                "path": agents_md,
                "always_loaded": True,
                "text": part,
            })
    for path in sorted(glob.glob(os.path.join(agents_root, "skills", "*", "SKILL.md"))):
        rel = os.path.relpath(path, agents_root)
        units.append({
            "id": rel,
            "path": path,
            "always_loaded": False,
            "text": open(path, encoding="utf-8").read(),
        })
    return units


def eval_unit(unit: dict, api_key: str) -> dict:
    meta = {
        "unit_id": unit["id"],
        "always_loaded": unit["always_loaded"],
        "char_count": len(unit["text"]),
    }
    combined = (
        f"{GLOBAL_CONTEXT}\n\n"
        f"UNIT_META: {json.dumps(meta)}\n\n"
        f"--- CONTENT START ---\n{unit['text']}\n--- CONTENT END ---"
    )
    payload = {"model": "gpt-6-luna", "input": combined, "questions": QUESTIONS}
    req = urllib.request.Request(
        "https://api.openai.com/v1/decisions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    probs = {a["name"]: a.get("probability", 0.0) for a in data.get("answers", [])}
    return {"id": unit["id"], "usage": data.get("usage", {}), "probs": probs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.agents"))
    ap.add_argument("--key-file", default=None)
    ap.add_argument("--threshold", type=float, default=0.50)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    api_key = open(args.key_file, encoding="utf-8").read().strip() if args.key_file else os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        sys.stderr.write("SKIP: OPENAI_API_KEY not set (pass --key-file or set env var).\n")
        return 2

    units = load_units(args.root)
    t0 = time.time()
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for res in ex.map(lambda u: eval_unit(u, api_key), units):
            results.append(res)
    wall = round(time.time() - t0, 2)
    total_in = sum(r["usage"].get("input_tokens", 0) for r in results)

    hits = []
    for r in results:
        p = r["probs"]
        for i in range(1, 13):
            lid = f"L{i}"
            prob = p.get(lid, 0.0)
            if lid == "L3" and p.get("EX_has_escape_hatch", 0.0) >= 0.70:
                continue
            if lid == "L9" and p.get("EX_independence_required", 0.0) >= 0.70:
                continue
            if lid == "L6" and p.get("EX_security_boundary", 0.0) >= 0.70:
                continue
            if prob >= args.threshold:
                hits.append({"unit": r["id"], "predicate": lid, "probability": round(prob, 3)})
    hits.sort(key=lambda h: (-h["probability"], h["unit"], h["predicate"]))

    if args.json:
        print(json.dumps({"wall_s": wall, "input_tokens": total_in, "est_cost_usd": round(total_in / 1e6 * 0.10, 5), "hits": hits}, indent=2))
    else:
        print(f"Scanned {len(units)} units in {wall}s ({total_in} input tokens, ~${total_in/1e6*0.10:.4f}); {len(hits)} hits >= {args.threshold:.2f}:")
        for h in hits:
            print(f"  {h['probability']:.3f}  {h['predicate']:3s}  {h['unit']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
