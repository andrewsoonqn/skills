# Motion Capture Reference

Use `scripts/record_app.py` with a two-step **Record -> Stamp** pipeline so top pills never overlap and the multimodal judge always watches unobstructed footage.

## 1. Record (clean footage + KeyCastr bezel + stage marks)

```sh
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
  /Users/andrewsoon/.agents/skills/verify-app/scripts/record_app.py record \
  --plan plan.json \
  --out /tmp/raw.mp4 \
  --marks /tmp/raw.marks.json \
  --mode annotated
```

- Pass `--plan -` to read JSON from stdin.
- Pass `--mode raw` (no `--out`) for fast headless checks without video encoding.
- `record` renders only the `ghost_path.py` pointer, orange click rings, and bottom-right KeyCastr bezels (`key_bezel.py`, `⌃⌥⇧⌘↩⎋⇥⌫␣`, 500 ms grouping, 2200 ms fadeout). It never bakes a top pill into the video.
- Set `GIF_CURSOR_SPEED` (or `"cursor_speed"` in JSON, default `1`; e.g. `1.25` takes 800 ms instead of 1000 ms) to scale pointer travel globally without changing click/hold/key timing.

### Plan schema

```json
{
  "url": "http://localhost:3000",
  "viewport": [1280, 800],
  "cursor_speed": 1.25,
  "steps": [
    { "stage": "1/3 Type query", "caption": "Type query", "action": "type", "selector": "#search", "text": "hello" },
    { "stage": "2/3 Submit", "caption": "Submit with Enter", "action": "press", "key": "Enter" },
    { "stage": "3/3 Hover result", "caption": "Hover tooltip", "action": "move", "selector": "#results .item" }
  ]
}
```

Supported actions: `move`, `click`, `type`, `press`, `scroll`, `wait`, and `screenshot` (saves raw PNG to `out`; if `highlight` selector is set, also saves `<stem>.annotated.png`).

## 2. Stamp (single top-pill pass, zero overlap)

- **Plain micro-demo (no top pill):** Skip `stamp` and embed `/tmp/raw.mp4` (or `.gif`) directly.
- **Demo/tour with neutral chapter captions:** Omit `--verdicts`:
  ```sh
  /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
    /Users/andrewsoon/.agents/skills/verify-app/scripts/record_app.py stamp \
    --in /tmp/raw.mp4 --marks /tmp/raw.marks.json --out /tmp/demo.mp4
  ```
- **Verified run (after the LM judge watches `/tmp/raw.mp4`):** Pass per-stage verdicts (`PASS` or `FAIL` for every stage; missing verdicts exit 2):
  ```sh
  /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
    /Users/andrewsoon/.agents/skills/verify-app/scripts/record_app.py stamp \
    --in /tmp/raw.mp4 --marks /tmp/raw.marks.json --out /tmp/verified.mp4 \
    --verdicts - <<'JSON'
  [
    { "stage": 1, "verdict": "PASS", "reason": "Text appears in input cleanly" },
    { "stage": 2, "verdict": "PASS", "reason": "Enter adds item to list" },
    { "stage": 3, "verdict": "PASS", "reason": "Tooltip appears centered above Add" }
  ]
  JSON
  ```

Output extension controls format: `.mp4` (H.264, scrubbable, default for flows >5s and tours) or `.gif` (20fps palette-optimized, for <=5s micro-interactions or `show_ui` image galleries).

## Choreography and hygiene

- Animate the user, not only the UI: travel -> hover beat -> click ring -> UI reaction -> readable hold (~0.8-1.2 s).
- Start each move from the pointer's resting point; never wander between clicks.
- Skip the synthetic pointer only when the user asks for a raw recording or when the footage already shows a real OS cursor.
- Before handing back an MP4 or GIF, confirm the file exists, has non-zero size, and decodes cleanly.
- To extract stills from a recording for PRs:
  ```sh
  ffmpeg -i v.mp4 -vf "fps=1/4,scale=1400:-1,tile=3x3" -frames:v 1 sheet.png
  ffmpeg -ss <t> -i v.mp4 -frames:v 1 frame.png
  ```
