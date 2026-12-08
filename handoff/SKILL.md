---
name: handoff
description: Generate an immutable, SHA-anchored handoff snapshot for another session, agent, or human. Supports Compact (default) and Lossless (full transcript + safeguard pass) modes.
argument-hint: "What will the next session focus on? (add --lossless for a full transcript brief)"
disable-model-invocation: true
---

# Handoff

Generate a disposable, **immutable** snapshot at the moment control moves (session reset, PR takeover, model or agent switch, or human handoff). Never patch an old handoff in place; regenerate a fresh one on the next transfer.

## Core rules

- **Anchor and disclaimer:** Stamp `repo`, `branch@SHA`, timestamp, and this one-line header note at the top of every handoff (Compact and Lossless): *"Agent-written immutable snapshot (branch@SHA). Assume the user has not read every line: brief the user in plain language as you go, distill only what the next task needs, and verify external claims against primary sources."*
- **Pointers over prose:** Reference exact files, commits, PRs, issues, ADRs, and primary URLs/docs for external frameworks by path or URL rather than paraphrasing them from memory or duplicating code state that will drift on the next commit.
- **Record what lost:** Include `Decisions + rejected options` (git diffs show what shipped, never what was rejected and why).
- **Redact secrets:** Strip API keys, tokens, passwords, and private credentials.
- **Output location:** Save to the OS temp directory (not inside the repo working tree) and link the path in chat.

## Mode 1: Compact (default)

~1-page packet tailored to the next receiver (if the user passed an argument, scope the packet to that focus):

1. **Anchor:** `repo`, `branch@SHA`, timestamp, and the header disclaimer above (verify against current git state; regenerate instead of editing).
2. **Goal and acceptance checks:** What is being built and how to verify it.
3. **Decisions and rejected options:** Settled choices plus what was rejected and why.
4. **Pointers:** Exact file paths, commits, PR/issue URLs, and artifacts.
5. **Suggested skills:** Which skills the next agent should load.
6. **Next concrete step:** The immediate action to take first, plus any open questions.

## Mode 2: Lossless (`--lossless` or "full brief")

Use for messy, multi-turn discussions where losing exact user wording, corrections, or failed attempts would be costly.

1. **Read the real transcript in a helper:** Do not brief from a compacted recap. Read the full transcript (turns, tool traces, subagent reports, and produced files) from the first relevant message to the latest.
2. **Restructure by topic without dropping content:** Keep user turns verbatim or near-verbatim (especially corrections and reversals), keep every assistant claim, number, code block, and caveat, and mark decided vs open vs superseded items. Include a **Sources** section (title, author, date, URL, judgment) and a **Turn index** at the end.
3. **Final safeguard pass (separate pass):** Walk every user turn, assistant reply, tool trace, and produced file one by one. Fix any dropped correction, unread trace, or unanswered question (or flag what cannot be recovered under Open questions).
4. **Deliver:** Save as `.md` and send the path with a 1-2 line note (do not paste the body in chat). If the brief records a lasting workflow change, offer `to-post` once.
