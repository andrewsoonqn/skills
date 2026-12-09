---
name: frontend-design
description: Use when designing, reviewing, or implementing user-facing frontend interfaces; especially when comparing UI patterns, producing interactive visual variants, refining approved designs, or checking visual quality.
---

# Frontend design

Use this skill when a task changes a user-facing interface. Follow the user's brief and the product's existing design system; the guidance below informs decisions but does not override explicit requirements.

Before designing new screens, changing layouts, or auditing an interface, read [rules.md](references/rules.md) and [smells.md](references/smells.md) (escape hatch: skip for trivial copy, spacing, or token tweaks that preserve the existing layout). For new web apps without an established frontend stack, also read [stack.md](references/stack.md). Apply them within the requested scope.

Consult `pick-model` when choosing thinking effort for UI work and delegated subagents, scaling effort to task complexity instead of using a fixed floor. Search the project's component registry (`shadcn`) and published open-source packages before building custom steppers, avatars, waveforms, charts, or composite controls from scratch.

## Workflow

1. **Restate the intent and inspect the real interface.** Read the relevant code and design context before proposing a change. Identify the actual screen, state, viewport, data, and constraints. Separate verified behavior from a mock or an assumption.
2. **Clarify only unresolved choices that materially affect the result.** Ask a few focused questions when needed; do not make the user decide details already determined by the brief, code, or design system. Do not block on questions when reasonable choices can be shown as variants.
3. **Inspect a reference, then get a rough whole screen working first.** Start with the supplied screenshot or the closest existing product screen. If neither settles the design, inspect a relevant real flow on Mobbin or another accessible source. Name the screen, link or identify the reference, and say which decision it informs. If unavailable, report the gap and use the closest verified local pattern. Build a rough version of the whole screen with real content before comparing components. Then compare options for one component at a time inside that screen, and put the chosen one back before moving to the next. Build a component in isolation only for a shared design-system part or a state you cannot reach in the running app. Skip a new design round for an approved design, an explicit direct implementation request, or a fix that preserves the existing pattern.
4. **Build in the real app and show real captures.** For existing apps, implement changes directly in the running app (on a branch or worktree when exploring) and capture real screenshots or a short walkthrough recording via `walkthrough` rather than mocking app components in standalone HTML. For open-ended visual exploration (or when the user asks to "roll" or "gacha"), follow [gacha.md](references/gacha.md) to spawn three independent parallel subagents with hidden variation seeds and present them neutrally as `A / B / C / O`. Use a standalone offline HTML page only when explicitly requested for an isolated greenfield concept.
5. **Verify the prototype.** Exercise every control, replay, and state toggle; check the target viewport, text clipping, and scroll in both directions. Include narrow layouts only when mobile is requested or existing responsive behavior is affected. Check the browser console and external requests when practical. Use representative sample data, clearly label it as sample/preview data, and never present a prototype as live product behavior.
6. **Present useful visual evidence.** Render the actual changed screen at the requested viewport and capture meaningful full-screen screenshots (or a video for a flow). Annotate or box the relevant element when that helps. An isolated component capture is appropriate only when requested. A page load or a successful build alone is not visual verification.
7. **Get approval before implementation.** Present the alternatives and their trade-offs. Implement only the user's approved design; do not silently treat a proposal, prototype, or lack of response as approval. Call it the **approved design**, not a “locked mock.” If the user asks to skip exploration or implement directly, follow that instruction.
8. **Implement and re-check.** Apply the approved design with focused changes that follow local patterns. Run relevant checks (including `~/.agents/scripts/check-punctuation --diff`) and visually inspect the implemented state at the target viewport. Report what was verified and any visual checks you could not perform.

## Visual audit

Inspect the rendered interface against the shared frontend rules, or spawn a blank-context async reviewer using [REVIEW.md](REVIEW.md) plus the captured screenshots and user brief. Report concrete violations with screenshots of the affected states, not a generic checklist of advice. Keep verification within the requested scope and the applicable verification-round limit.

## Validation checklist

- [ ] The implementation or prototype addresses the actual requested screen and state.
- [ ] Alternatives are meaningfully different; any referenced screens are real, viewed, and linked.
- [ ] Existing registry or open-source primitives were checked before building custom composite controls.
- [ ] Labels, icons, facts, recommendations, and outcome states are not duplicated or misleading.
- [ ] Text contrast, alignment, pill wrapping, spacing, and nested corners are checked at the target viewport.
- [ ] Every interaction works; motion does not jump; scrolling works in both directions.
- [ ] Requested viewports and affected existing responsive behavior are checked. Disclosures keep secondary information secondary.
- [ ] Sample data is identified; screenshots show the meaningful full-screen state.
- [ ] The user approved the design before implementation, unless they explicitly requested direct implementation.
- [ ] Relevant code checks and a visual check of the implemented UI are reported separately and accurately.
