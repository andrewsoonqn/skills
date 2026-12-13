---
name: verify-app
description: Verify UI or user-facing changes against the live app and produce inline visual proof. Use after every UI change, including follow-up tweaks, or when asked for a full-coverage UI tour.
---

# Verify App

Prove that a UI change works on the real target surface using a **Record -> Judge -> Stamp** loop, fix failures before handing back, and deliver reviewer-ready inline proof.

## 1. Boot

1. Check the repo for `.agents/skills/run-app/SKILL.md` or `package.json` scripts to find how to boot services, seed data, and log in.
2. Boot the app locally (or open the target URL). If a credential, login, or MFA step blocks you, use the harness's secret-request tool or let the user complete it directly.
3. Track whether you had to discover boot or login steps from scratch (needed for step 4).

## 2. Record and judge (tight loop)

1. Inspect `git diff <base>...HEAD` (or working tree changes). Write a 3-5 step plan covering the affected flows, transitions, and requested viewports (or full state coverage when asked for a tour/showcase).
2. **Record clean footage:** Run against the real app using [references/record.md](references/record.md) (`scripts/record_app.py record` for web, or harness device tools for native mobile). For interactive flows, `record` captures pointer travel (`ghost_path.py`), orange click rings, and live bottom-right KeyCastr bezels (`key_bezel.py`), with **no top pill baked in**, plus `stage_marks.json` and console/network errors. For static tweaks, capture a full-screen PNG (keeping the raw original alongside any highlighted copy).
3. **Judge visually:** Watch the recorded clip (or contact sheet/frames) and inspect `stage_marks.json` (console errors, uncaught exceptions, failed requests) against the user brief and [the frontend review rubric](../frontend-design/REVIEW.md). When independent judgment matters, pass only the brief, rubric, and clean footage to a blank-context multimodal reviewer. Decide `PASS` or `FAIL` for every stage.
4. **Fix and repeat:** If any stage fails or runtime errors appear, fix the root cause and re-run from step 2 until every stage passes.

## 3. Stamp and hand off

1. Once green, package the final inline proof matching `AGENTS.md`:
   - **Verified interactive flow:** Run `scripts/record_app.py stamp` with the judge's per-stage verdicts to composite the top pill once onto the clean footage (blue while running, flipping cleanly in place to green `PASS` / red `FAIL` at each stage end, plus harness-computed summary tally). Output scrubbable H.264 MP4 for >5s flows and tours, or looping GIF for <=5s micro-interactions and `show_ui` galleries. Keep to 1-3 coherent clips.
   - **Plain demo or tour (no pass/fail verification):** Deliver the clean `record` clip directly (zero top pill), or run `stamp` without `--verdicts` for neutral chapter captions.
   - **Static tweak:** Embed the full-screen PNG (highlighted in context).
2. Confirm no secrets or private data appear in any capture.
3. Embed the fresh capture inline in your handoff so the user can judge it without switching projects or recreating state. Report observations, `REVIEW.md` findings (Severe, Warnings, Info), and any untested gaps separately from code checks.
4. Close any browser tab you opened unless the user asked to keep it open.

## 4. Save setup (only if needed)

If no `.agents/skills/run-app/SKILL.md` existed and you had to discover how to boot, seed, or log into the app, propose one concise draft (boot command, env/seed step, login flow, target URL) and ask: `"Want me to save this as .agents/skills/run-app/SKILL.md in this repo?"`. Write it only after confirmation.

## Verify

- Every planned stage ran against the real app and was visually judged `PASS` from the actual recording (not a build-only check).
- Transitions and interactive states are proven with motion, pointer travel, and KeyCastr keystrokes, with zero secrets visible and zero overlapping overlays.
- Any newly discovered boot/login flow triggered one concise `run-app` proposal.
