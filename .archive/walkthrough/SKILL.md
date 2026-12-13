---
name: walkthrough
description: Run a diff-scoped visual walkthrough of a live app, capture screenshots or a short recording, and review the visual evidence. Use after every UI or user-facing change, including follow-up tweaks.
---

# App Walkthrough

Verify a change by running the actual app on the target surface and producing reviewer-ready visual proof.

## 1. Setup

1. Check the repo for `.agents/skills/run-app/SKILL.md` or `package.json` scripts to find how to boot services, seed data, and log in.
2. Boot the app locally (or open the preview/staging URL). If a credential, login, or MFA step blocks you, use the harness's secret-request tool or let the user complete it directly.
3. Track whether you had to discover the boot/login steps from scratch (needed for step 4).

## 2. Diff-Scoped Test Plan

1. Inspect `git diff <base>...HEAD` (or working tree changes).
2. Write a 3-5 step verification plan covering **only** the affected user flows, states, and requested viewports. Do not run a full regression sweep.

## 3. Execute and Capture

1. Drive the real app using the harness's browser or mobile/simulator automation tools. Exercise real controls and state transitions, not mocked pages.
2. Capture full-screen screenshots of affected states (and a short recording for interactive flows). For a small tweak, highlight the changed element within the surrounding screen rather than cropping to the element alone. For video stills, generate a contact sheet:
   ```sh
   ffmpeg -i v.mp4 -vf "fps=1/4,scale=1400:-1,tile=3x3" -frames:v 1 sheet.png
   ffmpeg -ss <t> -i v.mp4 -frames:v 1 frame.png
   ```
3. Check browser console and network errors. Verify no secrets or private data appear in captures.
4. Close any browser tab you opened unless the user asked to keep it open.

## 4. Visual Review, Report, and Setup Capture

1. **Visual review:** Review the captures against the user brief and [the frontend review rubric](../frontend-design/REVIEW.md). When independent judgment matters, give a blank-context reviewer only those inputs. Report Severe, Warnings, and Info findings alongside your functional walkthrough results.
2. The user may be switching among up to 10 projects. Show the fresh capture in the handoff so they can see the change without finding the app or recreating the state. When a user-accessible live preview is available, also include a descriptive link to the affected screen. If the state cannot be linked directly, give the shortest step to reach it. Report observations and any untested gaps separately from code checks.
3. **Post-run skill suggestion:** If no `.agents/skills/run-app/SKILL.md` existed and you had to figure out how to boot, seed, or log into the app, propose a short draft (boot command, env/seed step, login flow, target URL) and ask: `"Want me to save this as .agents/skills/run-app/SKILL.md in this repo?"`. Write it only after confirmation.

## Verify

- Every step in the diff-scoped plan ran against the real app (not a build-only check).
- Captures show the meaningful full-screen state with no secrets.
- Any newly discovered boot/login flow triggered one concise `run-app` skill proposal.
