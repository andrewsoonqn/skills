---
name: verify-app
description: Verify UI or user-facing changes against the live app and produce inline visual proof. Use after every UI change, including follow-up tweaks, or when asked for a full-coverage UI tour.
---

# Verify App

Prove that a UI change works on the real target surface, fix failures in a tight loop, and deliver reviewer-ready inline proof.

## 1. Boot

1. Check the repo for `.agents/skills/run-app/SKILL.md` or `package.json` scripts to find how to boot services, seed data, and log in.
2. Boot the app locally (or open the target URL). If a credential, login, or MFA step blocks you, use the harness's secret-request tool or let the user complete it directly.
3. Track whether you had to discover boot or login steps from scratch (needed for step 4).

## 2. Verify (tight raw loop)

1. Inspect `git diff <base>...HEAD` (or working tree changes). Write a 3-5 step plan covering the affected flows, transitions, and requested viewports (or full state coverage when asked for a tour/showcase).
2. Run against the real app using headless Playwright (`scripts/record_app.py --mode raw`) for web, or the harness's mobile/device tools for native apps. Use real controls and state transitions, not mocks.
3. Check browser console errors, uncaught exceptions, and failed network requests. Review rendered states against the user brief and [the frontend review rubric](../frontend-design/REVIEW.md). When independent judgment matters, pass only the brief, rubric, and captures to a blank-context reviewer.
4. If any check fails, fix the root cause and re-run until every planned stage passes.

## 3. Record final proof

1. Once green, produce inline proof matching `AGENTS.md`:
   - Static layout or copy tweak: full-screen real-app PNG with the changed area highlighted in context (keep the raw original alongside any annotated copy).
   - Interactive flow, hover, keystroke, or multi-state transition: run one clean annotated pass using [references/record.md](references/record.md) (pointer travel, click rings, key badges, and floating stage/verdict pill). Output scrubbable H.264 MP4 for >5s flows and tours, or looping GIF for <=5s micro-interactions and `show_ui` galleries. Keep to 1-3 coherent clips.
2. Confirm no secrets or private data appear in any capture.
3. Embed the fresh capture inline in your handoff so the user can judge it without switching projects or recreating state. Report observations, `REVIEW.md` findings (Severe, Warnings, Info), and any untested gaps separately from code checks.
4. Close any browser tab you opened unless the user asked to keep it open.

## 4. Save setup (only if needed)

If no `.agents/skills/run-app/SKILL.md` existed and you had to discover how to boot, seed, or log into the app, propose one concise draft (boot command, env/seed step, login flow, target URL) and ask: `"Want me to save this as .agents/skills/run-app/SKILL.md in this repo?"`. Write it only after confirmation.

## Verify

- Every planned stage ran against the real app and passed (not a build-only check).
- Transitions and interactive states are proven with motion (not start/end stills alone), with no secrets visible.
- Any newly discovered boot/login flow triggered one concise `run-app` proposal.
