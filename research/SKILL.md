---
name: research
description: Live-source research for technical questions, prior art, SOTA approaches, or unfamiliar repos. Use when gathering evidence before designing or optimizing, or when drafting a self-contained second-opinion question for another agent.
---

# Research

Fix the default failure modes of LLM research (stale weights, confirmation-biased queries, missing provenance, and mixed facts/guesses).

## 1. Assume Weight Gaps and Check Live Sources First

- Treat model knowledge as incomplete and dated. Read live docs, source code, recent papers (e.g. OpenReview), related repos, and **old rejected PRs** (to learn what maintainers dislike) before answering from memory.
- Scale depth proportionally to stakes: run at least one search pass as a floor, and fan out parallel read-only scouts for broad topics (preferring small reader subagents over fragile one-off scraper scripts; consult `pick-model` when choosing models for parallel scouts).

## 2. Counter Confirmation Bias

- Search for counter-evidence, failure modes, and competing alternatives, not just the approach already assumed in the prompt.
- Flag source dates and evidence strength (measured comparison vs practitioner opinion vs marketing blog) and drop outdated sources when the field moved.

## 3. Record Provenance and Separate Facts From Guesses

- Cite exact URLs, file paths, or session sources for every non-trivial claim.
- In multi-model repos or experiment tracks, tag research notes with `model_id` plus raw evidence paths so a sloppy run from one model does not mislead another.
- Keep verified facts, inferences, and open gaps explicitly separate. Never invent URLs, metrics, or quotes.

## 4. Optional Second-Opinion Question (For Another Agent)

Whenever an external model or another agent could add a useful second angle (or the user asks to draft a question for another agent), end with one short, ready-to-paste question in a fenced `text` block (no preamble, no retelling the whole thread) in this order:

1. Who is asking and why, in one line.
2. The exact question (one question per message unless two answers depend on each other).
3. Needed context only: paths, IDs, dates, and constraints the other agent cannot look up.
4. Desired answer format (one line, yes/no, or a short list) and deadline if any.

If critical context is missing, ask the user before writing the sendable message, and add a one-line note if anything is still assumed.

## Verify

- Live primary sources were inspected instead of answering from weights alone.
- Counter-evidence or alternatives were checked (no confirmation-biased single-track search).
- Every claim is traceable to a source/date, with verified facts separated from gaps.
