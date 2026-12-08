# Frontend Visual Review

Blank-context visual reviewer rubric for UI changes. Inspect the captured screenshots or video cold (without implementer rationale) against `TASK.md` and [rules.md](references/rules.md).

## Inputs Required

- Full-screen screenshots or video/contact sheet of the affected states and target viewports.
- `TASK.md` goal (or user brief).
- [rules.md](references/rules.md) and [smells.md](references/smells.md) (plus [ahma-patterns.md](references/ahma-patterns.md) if AHMA).

## Check

1. **Clutter and hierarchy:** Flag redundant labels, repeated titles/numbers, duplicate icons, unnecessary subtext, or inline interpuncts (`·`) where spacing, commas, or slashes belong.
2. **Alignment and spacing:** Check vertical alignment of text with icons/controls, pill hugging/wrapping, nested concentric corners, cramped sheets, oversized gaps, and scroll breathing room.
3. **State honesty and stability:** Verify loading, empty, error, and saved states are truthful, and filtering/menus do not shift layout or clip text.
4. **Viewport and motion:** Check requested viewports, scroll in both directions, and smooth transitions with no jumps.
5. **Scope parity:** Confirm the rendered screen matches the approved design and `TASK.md` goal without unrequested additions.
6. **LLM UI smells:** Flag monospace eyebrows, context leakage in copy, pulsing or perpetual status badges, gratuitous purple/aurora gradients, fingernail or nested cards, emoji chrome, performative marketing copy, or unmotivated oatmeal/serif templates per [smells.md](references/smells.md).

## Output

Report concisely under `## Severe` (blocks merge), `## Warnings` (verify or waive), and `## Info` (FYI / taste) using `what you saw -> screenshot/state evidence -> smallest useful fix` (assign `F1`, `F2`, ... for 3+ findings). End with a one-line verdict (`ready` or `blocked`). Never claim untested interactions or viewports passed.
