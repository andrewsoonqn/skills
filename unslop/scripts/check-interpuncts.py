#!/usr/bin/env python3
"""Deterministic lint for interpuncts / middle dots (U+00B7) in diffs or files.

Flags literal middle dots (`·`), HTML entities (`&middot;`, `&centerdot;`,
`&#183;`, `&#xb7;`), and Unicode escapes (`\\u00b7`, `\\u{b7}`, `\\xb7`,
`\\N{MIDDLE DOT}`). Intentionally allows standard bullets (`•`).

Usage:
  check-interpuncts.py [--diff [REF]] [--staged]
  check-interpuncts.py PATH [PATH ...]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

INTERPUNCT_RE = re.compile(
    r"\u00b7"
    r"|&(?:middot|centerdot);"
    r"|&#(?:0*183|x0*b7);"
    r"|\\u00b7|\\u\{0*b7\}|\\xb7|\\N\{MIDDLE DOT\}",
    re.IGNORECASE,
)

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def scan_text(label: str, text: str) -> list[str]:
    hits: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        m = INTERPUNCT_RE.search(line)
        if m:
            hits.append(f"{label}:{lineno}: found {m.group(0)!r} in {line.strip()!r}")
    return hits


def scan_paths(paths: list[Path]) -> list[str]:
    hits: list[str] = []
    for raw in paths:
        targets = [raw] if raw.is_file() else [p for p in raw.rglob("*") if p.is_file()]
        for path in sorted(targets):
            if ".git" in path.parts:
                continue
            try:
                data = path.read_bytes()
            except OSError as exc:
                hits.append(f"{path}:0: unreadable ({exc})")
                continue
            if b"\x00" in data:
                continue
            hits.extend(scan_text(str(path), data.decode("utf-8", errors="replace")))
    return hits


def scan_diff(ref: str | None, staged: bool) -> list[str]:
    cmd = ["git", "diff", "-U0", "--no-color"]
    if staged:
        cmd.append("--cached")
    elif ref:
        cmd.append(ref)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr or "git diff failed\n")
        sys.exit(2)

    hits: list[str] = []
    current_file = "<diff>"
    lineno = 0
    for line in proc.stdout.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            continue
        if line.startswith("@@ "):
            hm = HUNK_RE.match(line)
            lineno = int(hm.group(1)) if hm else 0
            continue
        if line.startswith("+") and not line.startswith("+++"):
            content = line[1:]
            m = INTERPUNCT_RE.search(content)
            if m:
                hits.append(
                    f"{current_file}:{lineno}: found {m.group(0)!r} in {content.strip()!r}"
                )
            lineno += 1
    return hits


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check diffs or files for interpuncts (U+00B7).")
    parser.add_argument("paths", nargs="*", help="Files or directories to scan directly.")
    parser.add_argument(
        "--diff",
        nargs="?",
        const="",
        default=None,
        metavar="REF",
        help="Scan added lines in `git diff [REF]` (default when no paths are given).",
    )
    parser.add_argument(
        "--staged",
        action="store_true",
        help="Scan added lines in `git diff --cached`.",
    )
    args = parser.parse_args(argv)

    if args.paths:
        hits = scan_paths([Path(p) for p in args.paths])
    else:
        ref = args.diff if args.diff else None
        hits = scan_diff(ref=ref, staged=args.staged)

    if hits:
        for hit in hits:
            print(f"FAIL: {hit}", file=sys.stderr)
        return 1
    print("OK: no interpuncts found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
