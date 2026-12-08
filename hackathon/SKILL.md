---
name: hackathon
description: Use for a hackathon build or demo sprint when the user needs a demonstrable end-to-end flow under a deadline.
---

# Hackathon build

1. Name the decisive interaction: who does what, on which surface, and what visible result makes the demo succeed? Use the existing brief. Identify the deadline, what must work live, what may be seeded, and what to cut first. If the deadline is unknown, keep the slice small rather than inventing one.
2. For UI work, use `frontend-design`. Reuse the supplied reference or the existing product screen. If starting without a design system, use [the UI kit](UI-KIT.md) as a starting point. Build the decisive interaction first, inside a rough whole screen with real content. Then show 2–3 options for one component at a time inside that screen, and put the chosen one back before moving to the next. If the design is settled or the user requests direct implementation, build that direction without another selection round.
3. Wire the shortest complete path through the UI and backend. Agree on one example input, result, and failure state before splitting work. Exercise the real dependency most likely to break the demo first. Keep fixtures visibly distinct from live results.
4. Rehearse on the target surface from a fresh start. Perform the decisive interaction, check its result against the expected state, then exercise failure and recovery. Record the working interaction. If only the prototype or frontend works, name the missing dependency.

## Verify

Before demoing or submitting, run a blank-context readiness check using [REVIEW.md](REVIEW.md). Give the user the runnable build or accessible recording, how to repeat the check, and the status: demo, ready for review, merged, or live. Design approval does not authorize merge or deployment. Claim live only for the parts verified on the deployed target.
