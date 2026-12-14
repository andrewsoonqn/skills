---
name: verify-app
description: Verify application behavior against the real system after UI or user-facing changes, including follow-up tweaks, or when asked to check an existing flow and its side effects.
---

# Verify App

Establish what works, what failed, and what remains unknown. The model judges behavior against the brief. An action completing successfully only establishes that the driver performed it.

## Establish the claims

Use the request and the actual change to identify affected flows, transitions, viewports, and consequential side effects. Group actions by the behavior they check. For example, submitting an invalid update and reading the saved value again can answer one question, "Did the original survive?"

Check the repo's `.agents/skills/run-app/SKILL.md` or project scripts for boot, seed, and login instructions. Resolve missing credentials through the harness's secret request or user sign-in. Keep secrets and private data out of evidence, including key badges and request details.

## Gather evidence

Use the real target surface. Choose evidence that distinguishes success from a convincing false positive.

- For static UI, capture a full-screen PNG and keep the original alongside any highlighted copy.
- For behavior over time, use the [shared driver](references/record.md) on web or the harness device tools on native mobile. Keep the clean recording with its stage timings and observations. Include the trigger, immediate feedback, transition, settled state, and relevant effects elsewhere.
- For underlying behavior, inspect actual requests, logs, or state directly. A success toast alone cannot prove persistence. A fresh read can.

## Judge and retry

Review original footage for motion and use the [frontend rubric](../frontend-design/REVIEW.md) for visual quality. If video input is unavailable, inspect time-ordered frames around the relevant moments and state any limitations. A pair of stills cannot establish a smooth transition. For independent review, supply the brief, rubric, and original evidence without a proposed verdict.

Inspect runtime errors, failed actions, and network observations in context. When a claim calls for a rejection, explain the expected behavior in the verdict's observation and cite each matching log entry in `expected_errors` (see [error references](references/record.md#expected-errors)). Unaccounted errors still fail verification. For each claim, record the verdict, the factual observation, and where to find it in the evidence.

- `PASS` - the evidence establishes the expected behavior.
- `FAIL` - the evidence contradicts it. For implementation tasks, fix the cause and recheck affected behavior.
- `INCONCLUSIVE` - evidence is missing or ambiguous. Gather what's missing when possible.

Keep the final evidence and judgments together for presentation. A new take needs its own judgment. Report gaps, unresolved errors, and review findings separately from build and test results. Close tabs you opened unless the user needs them.

## Save setup only when useful

If you discovered a reusable boot, seed, or login flow and the repo lacks a run-app skill, offer a concise draft and ask before saving it.

## Verify

- Each claimed result is supported by observations from the relevant revision and surface.
- Unverified behavior is explicit. Fresh evidence is available for the presentation chosen in `AGENTS.md`.
