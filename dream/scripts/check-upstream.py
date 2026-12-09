#!/usr/bin/env python3
"""Check skills with metadata.upstream frontmatter against their upstream repos.

Scans <skills-root>/*/SKILL.md for metadata.upstream entries (repo, path, sha)
and uses `gh api` to list commits touching the upstream path since the recorded
SHA. Prints OK for up-to-date skills and UPDATE with the intervening commit
subjects for stale ones. With --diff, also prints the upstream compare patches.

Usage:
  check-upstream.py [--skills-root DIR] [--diff]
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---", re.DOTALL)


def parse_upstream_entries(text: str) -> list[dict]:
    """Minimal parser for metadata.upstream in YAML frontmatter.

    Supports a single mapping or a list of mappings with string values.
    """
    m = FRONTMATTER_RE.match(text)
    if not m:
        return []
    lines = m.group(1).splitlines()

    # Locate `metadata:` at indent 0, then `upstream:` one level deeper.
    meta_idx = None
    for i, line in enumerate(lines):
        if re.match(r"^metadata:\s*$", line):
            meta_idx = i
            break
    if meta_idx is None:
        return []

    up_idx = None
    for i in range(meta_idx + 1, len(lines)):
        line = lines[i]
        if re.match(r"^\S", line):
            break  # left metadata block
        if re.match(r"^\s+upstream:\s*$", line):
            up_idx = i
            break
    if up_idx is None:
        return []

    base_indent = len(lines[up_idx]) - len(lines[up_idx].lstrip())
    entries: list[dict] = []
    current: dict | None = None
    for line in lines[up_idx + 1:]:
        if not line.strip():
            break
        indent = len(line) - len(line.lstrip())
        if indent <= base_indent:
            break
        stripped = line.strip()
        if stripped.startswith("- "):
            current = {}
            entries.append(current)
            stripped = stripped[2:].strip()
            if not stripped:
                continue
        elif re.match(r"^\s+-\s", line):
            current = {}
            entries.append(current)
            continue
        if current is None:
            current = {}
            entries.append(current)
        kv = re.match(r"^(repo|path|sha):\s*(.+?)\s*$", stripped)
        if kv:
            current[kv.group(1)] = kv.group(2).strip('"').strip("'")
    return [e for e in entries if e]


def gh_api(endpoint: str) -> tuple[object | None, str]:
    proc = subprocess.run(
        ["gh", "api", endpoint], capture_output=True, text=True
    )
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout or "gh api failed").strip()
    try:
        return json.loads(proc.stdout), ""
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON: {exc}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Check skills with metadata.upstream against upstream repos."
    )
    parser.add_argument(
        "--skills-root",
        default=str(Path.home() / ".agents" / "skills"),
        help="Skills root directory (default: ~/.agents/skills).",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Print upstream compare patches for outdated entries.",
    )
    args = parser.parse_args(argv)

    root = Path(args.skills_root)
    targets: list[tuple[str, dict]] = []
    for skill_md in sorted(root.glob("*/SKILL.md")):
        skill = skill_md.parent.name
        try:
            text = skill_md.read_text()
        except OSError:
            continue
        for entry in parse_upstream_entries(text):
            targets.append((skill, entry))

    updates_found = False
    errors_found = False

    for skill, entry in targets:
        repo, path, sha = entry.get("repo", ""), entry.get("path", ""), entry.get("sha", "")
        label = f"{skill} ({repo}:{path})"
        if not (repo and path and sha):
            print(f"WARN: {label} incomplete upstream entry", file=sys.stderr)
            errors_found = True
            continue

        data, err = gh_api(f"repos/{repo}/commits?path={path}&per_page=10")
        if data is None:
            print(f"WARN: {label} failed: {err}", file=sys.stderr)
            errors_found = True
            continue
        if not isinstance(data, list) or not data:
            print(f"WARN: {label} failed: no commits returned", file=sys.stderr)
            errors_found = True
            continue

        latest = data[0]["sha"]
        if latest.startswith(sha) or sha.startswith(latest):
            print(f"OK: {label} up to date at {sha[:7]}")
            continue

        newer = []
        matched = False
        for commit in data:
            csha = commit["sha"]
            if csha.startswith(sha) or sha.startswith(csha):
                matched = True
                break
            newer.append(commit)
        if not matched and len(data) >= 10:
            print(
                f"WARN: {label} recorded sha {sha[:7]} not found in last 10 commits",
                file=sys.stderr,
            )

        updates_found = True
        print(f"UPDATE: {label} {sha[:7]} -> {latest[:7]} ({len(newer)} commit(s))")
        for commit in newer:
            csha = commit["sha"][:7]
            date = commit["commit"]["committer"]["date"][:10]
            subject = commit["commit"]["message"].splitlines()[0]
            print(f"  {csha} {date} {subject}")

        if args.diff:
            cmp_data, cmp_err = gh_api(f"repos/{repo}/compare/{sha}...{latest}")
            if cmp_data is None:
                print(f"WARN: {label} compare failed: {cmp_err}", file=sys.stderr)
                errors_found = True
                continue
            printed = False
            for f in cmp_data.get("files", []):
                fname = f.get("filename", "")
                if fname == path or fname.startswith(path + "/"):
                    patch = f.get("patch")
                    if patch:
                        print(f"--- a/{fname}\n+++ b/{fname}")
                        print(patch)
                        printed = True
            if not printed:
                # The compare files list truncates at 300 entries, so fall back
                # to per-commit patches scoped to the upstream path.
                for commit in reversed(newer):
                    cdata, cerr = gh_api(f"repos/{repo}/commits/{commit['sha']}")
                    if cdata is None:
                        print(f"WARN: {label} commit fetch failed: {cerr}", file=sys.stderr)
                        errors_found = True
                        continue
                    for f in cdata.get("files", []):
                        fname = f.get("filename", "")
                        if fname == path or fname.startswith(path + "/"):
                            patch = f.get("patch")
                            if patch:
                                print(f"--- a/{fname}\n+++ b/{fname}")
                                print(patch)

    if updates_found:
        return 1
    if errors_found:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
