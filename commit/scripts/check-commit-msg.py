#!/usr/bin/env python3
"""Deterministic check (or auto-wrap) for personal commit-message formatting rules.

Checks:
- Non-empty title under 50 chars
- Blank line between title and body (when body exists)
- Every non-URL body line under 50 chars (use --wrap to auto-wrap body paragraphs)
- No Co-authored-by trailer, Generated-with-Devin attribution, or Devin bot email
- No Devin git author or committer identity when run as a commit hook
"""
import os
import re
import sys
import textwrap

BOT_EMAIL = re.compile(
    r"(?:\d+\+)?devin-ai-integration\[bot\]@users\.noreply\.github\.com",
    re.IGNORECASE,
)


def devin_identity_errors() -> list[str]:
    errors: list[str] = []
    for role in ("AUTHOR", "COMMITTER"):
        name = os.environ.get(f"GIT_{role}_NAME", "").strip()
        email = os.environ.get(f"GIT_{role}_EMAIL", "").strip()
        if name.lower().startswith("devin"):
            errors.append(f"GIT_{role}_NAME uses Devin identity: {name!r}")
        if email.lower() == "devin@cognition.ai" or BOT_EMAIL.fullmatch(email):
            errors.append(f"GIT_{role}_EMAIL uses Devin identity: {email!r}")
    config_parameters = os.environ.get("GIT_CONFIG_PARAMETERS", "")
    if re.search(r"user\.name'?\s*=\s*'[^']*\bdevin\b", config_parameters, re.IGNORECASE):
        errors.append("git -c user.name uses Devin identity")
    if re.search(r"user\.email'?\s*=\s*'[^']*(?:devin@cognition\.ai|devin-ai-integration)", config_parameters, re.IGNORECASE):
        errors.append("git -c user.email uses Devin identity")
    return errors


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
    for idx, line in enumerate(lines, start=1):
        if re.match(r"^\s*co-authored-by:", line, re.I):
            errors.append(f"Line {idx}: Co-authored-by trailer is disallowed")
        if re.search(r"generated\s+with\s*\[devin\]", line, re.I):
            errors.append(f"Line {idx}: Generated-with-Devin attribution is disallowed")
        if BOT_EMAIL.search(line):
            errors.append(f"Line {idx}: Devin bot email is disallowed")
    for idx, line in enumerate(lines[2:], start=3):
        if "http://" in line or "https://" in line:
            continue
        if len(line) >= 50:
            errors.append(f"Line {idx}: length {len(line)} >= 50: {line!r}")
    errors.extend(devin_identity_errors())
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
