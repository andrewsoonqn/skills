# Motion Capture Reference

Use `scripts/record_app.py` to run headless Playwright plans in `raw` mode (fast verification) or `annotated` mode (human-watchable MP4/GIF with pointer travel, click rings, key badges, and a floating stage/verdict pill).

## CLI usage

```sh
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
  /Users/andrewsoon/.agents/skills/verify-app/scripts/record_app.py \
  --plan plan.json \
  --out /tmp/verify-proof.mp4 \
  --mode annotated
```

- Pass `--plan -` to read JSON from stdin.
- Pass `--mode raw` (no `--out`) during the agent's internal fix loop to skip video encoding and slow cursor travel.
- Output extension controls format: `.mp4` (H.264, scrubbable, default for flows >5s and tours) or `.gif` (20fps palette-optimized, for <=5s micro-interactions or `show_ui` image galleries).
- Set `GIF_CURSOR_SPEED` (or `"cursor_speed"` in JSON, default `1`; e.g. `1.25` takes 800 ms instead of 1000 ms) to scale pointer travel globally without changing click/hold/key timing.

## Plan schema

```json
{
  "url": "http://localhost:3000",
  "viewport": [1280, 800],
  "cursor_speed": 1.25,
  "final_pill": "All checks passed",
  "steps": [
    { "stage": "1/3 Type query", "action": "type", "selector": "#search", "text": "hello" },
    { "stage": "2/3 Submit", "action": "press", "key": "Enter" },
    { "stage": "3/3 Confirm result", "action": "assert_text", "selector": "#results", "contains": "hello" }
  ]
}
```

Supported actions:
- `move`: travel with `ghost_path.py` to `selector` or `xy: [x, y]`, pause `hover_ms` (default 450).
- `click`: travel, hover pause (`hover_ms`), orange click ring, click, hold (`hold_ms`, default 800).
- `type`: optional `selector`/`xy` click, display key badge (`key_badge: true`), type `text` with `delay_ms`.
- `press`: display keycap badge (`Cmd + K`, `Enter`, `Esc`), send `page.keyboard.press(key)`.
- `scroll`: smooth wheel scroll by `delta_y`.
- `wait`: pause `ms`.
- `screenshot`: save raw PNG to `out`; if `highlight` selector is set, also save `<stem>.annotated.png` with an orange box around the element.
- `assert_visible` / `assert_text`: verify DOM state and turn the floating pill green (`PASS`) or red (`FAIL`). Returns exit code 1 on failure while still saving the recording.

## Choreography and hygiene

- Animate the user, not only the UI: travel -> hover beat -> click ring -> UI reaction -> readable hold (~0.8-1.2 s).
- Start each move from the pointer's resting point; never wander between clicks.
- Skip the synthetic pointer only when the user asks for a raw recording or when the footage already shows a real OS cursor.
- Before handing back an MP4 or GIF, confirm the file exists, has non-zero size, and decodes cleanly (and check JSON output for zero unexpected `console_errors`, `page_errors`, or `failed_requests`).
- To extract stills from a recording for PRs:
  ```sh
  ffmpeg -i v.mp4 -vf "fps=1/4,scale=1400:-1,tile=3x3" -frames:v 1 sheet.png
  ffmpeg -ss <t> -i v.mp4 -frames:v 1 frame.png
  ```
