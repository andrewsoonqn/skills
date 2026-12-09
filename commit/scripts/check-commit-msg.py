#!/usr/bin/env python3
"""Deterministic check (or auto-wrap) for personal commit-message formatting rules.

Checks:
- Non-empty title under 50 chars
- Blank line between title and body (when body exists)
- Every non-URL body line under 50 chars (use --wrap to auto-wrap body paragraphs)
- No Co-authored-by trailer
"""
import re
import sys
import textwrap


def check_message(text: str) -> list[str]:
    lines = [l.rstrip("\r") for l in text.splitlines() if not l.startswith("#")]
    while lines and not lines[-1].strip():
        lines.pop()
    errors: list[str] = []
    if not lines or not lines[0].strip():
        return ["Empty commit title"]
    title = lines[0]
    if len(title) >= 50:
        errors.append(f"Title length {len(title)} >= 50: {title!r}")
    if len(lines) >= 2 and lines[1].strip() != "":
        errors.append("Missing blank line between title and body")
    for idx, line in enumerate(lines[2:], start=3):
        if re.match(r"^\s*co-authored-by:", line, re.I):
            errors.append(f"Line {idx}: Co-authored-by trailer is disallowed")
        if "http://" in line or "https://" in line:
            continue
        if len(line) >= 50:
            errors.append(f"Line {idx}: length {len(line)} >= 50: {line!r}")
    return errors


def wrap_message(text: str) -> str:
    lines = [l.rstrip("\r") for l in text.splitlines()]
    if len(lines) <= 2:
        return text
    head = lines[:2]
    body_blocks = "\n".join(lines[2:]).split("\n\n")
    wrapped = [
        textwrap.fill(b, width=49, break_long_words=False, break_on_hyphens=False)
        if b.strip()
        else ""
        for b in body_blocks
    ]
    return "\n".join(head) + "\n" + "\n\n".join(wrapped) + "\n"


def main() -> int:
    args = sys.argv[1:]
    do_wrap = "--wrap" in args
    paths = [a for a in args if a != "--wrap"]
    if paths:
        raw = open(paths[0], encoding="utf-8").read()
    else:
        raw = sys.stdin.read()
    if do_wrap:
        sys.stdout.write(wrap_message(raw))
        return 0
    errors = check_message(raw)
    if errors:
        for e in errors:
            sys.stderr.write(f"FAIL: {e}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
