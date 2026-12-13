---
name: gif-pointer-demo
description: Use when producing an animated GIF, motion study, or screencast-style demo of any UI interaction (hover, click, toggle, drag, modal, typing, tabs, toasts, menus). Ensures the demo shows how a user performs the interaction, not just the UI reacting.
---

# GIF UI demos show the pointer

When asked for an animated GIF or motion study of a UI interaction, animate the user, not only the UI:

- Draw a visible mouse pointer into every frame at its current position: a small arrow, roughly 15-20 px, white fill with a dark outline (or dark fill with white outline on dark backgrounds).
- Pointer travel: use `ghost_path.path(start, end, viewport=(w, h))`. Render `zip(points[1:], durations_ms)`. Each default move takes 1 second (50 steps of 20 ms), keeping 15% of the sideways bend and locally blending speed and heading at stroke joins. Set `GIF_CURSOR_SPEED` once per recording to scale all cursor travel, including drag and explicit travel durations (default `1`; `1.25` takes 800 ms instead of 1000 ms). Leave clicks, holds, and keyboard timing alone. Do not retime or reduce the bend again in the capture script.
- Mark every click with an expanding ring at the click point: 2-3 frames growing from about 8 px to 24 px radius, thin outline, in a clearly visible accent color such as orange.
- Choreography order: pointer travels to the target, pauses on hover for about 0.4 s, click ring plays, then the UI reacts. Hold each resulting state long enough to read (about 0.9-1.5 s). Start each new path from the pointer's actual resting point; do not wander between clicks.
- Every demo gets the pointer, including self-playing ones (progress bars, toasts, auto-cycling tabs): have the pointer visibly trigger the state change, for example click to start the upload, click to dismiss. A UI event that no one triggered reads as fake.
- Exceptions: skip the synthetic pointer only when the user asks for a raw recording, or when the footage already shows a real OS cursor (double cursors look broken).
- Base pixels: when a real screenshot of the actual UI exists, use it as the source. Otherwise render the component's real states per frame. Never hand-draw the UI in a way that misrepresents it.
- Show scripted keystrokes by default. With `playwright.sync_api`, use one `demo_components.Recorder` per recording. Call `rec.press(page.keyboard, "Enter")` or `rec.insert_text(page.keyboard, "hello")` to send the input and record its badge together. After each action, pass the updated screenshot with pointer and rings to `rec.add(image, ms)` or `rec.hold(image, ms)`. Save with `rec.save(path)`. The recorder groups rapid typing and fades badges without extending the recording.
- Use safe sample text. Keep secrets and private input out of recordings. Skip badges for raw footage or an existing keyboard overlay. Add no other labels or captions unless asked.
- Before returning the path, verify the GIF decodes, has the expected frame count and size, and loops.
