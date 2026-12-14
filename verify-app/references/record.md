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

### Logical stages and evidence

Use one stage for each behavior you want to judge, however many actions it takes. For example, replace the top-level `steps` above with this field inside the plan.

```json
{
  "stages": [
    {
      "name": "Search",
      "expectation": "Does the saved task appear?",
      "caption": "Find the saved task",
      "steps": [
        {"action":"type","selector":"#search","text":"Ship it"},
        {"action":"press","key":"Enter","observe":"#results .item"}
      ]
    }
  ]
}
```

An optional `observe` selector records the matched element's inner text in the action's `detail`. Choose a selector that identifies the settled state. Inspect the recording too. Action `ok` reports execution only. Stage `request_ids` refer to `network` entries by initiation time. Negative times precede capture. Background traffic may coincide with an action. Check method, path, response status, and independent evidence before inferring a connection. Query strings, headers, and bodies are omitted from these entries. Check paths, DOM text, logs, and footage for secrets.

### Judge and render

Keep the original video, marks, verdicts, and optional edits in separate files. Review the source and relevant logs before writing verdicts. For grouped stages copy `marks_sha256` from the record command's JSON output into the verdict file. The stage number identifies the relevant time range and actions. Add specific evidence references for claims that depend on other observations.

```json
{
  "marks_sha256": "<digest from this take>",
  "verdicts": [
    {"stage":1,"verdict":"PASS","observation":"Ship it appeared in the results","evidence":["stage 1, action 2"]}
  ]
}
```

Use `PASS`, `FAIL`, or `INCONCLUSIVE` with a concise factual observation for every stage. The older flat `steps` format takes one verdict per action and accepts a bare array with optional `reason`. Grouped judgments and judgments using `expected_errors` require a matching digest.

```sh
~/.agents/skills/verify-app/scripts/record_app.py stamp \
  --in /tmp/raw.mp4 --marks /tmp/raw.marks.json --out /tmp/verified.mp4 \
  --verdicts /tmp/verdicts.json --edits /tmp/edits.json
```

Omit `--edits` for the original order and framing. Omit `--verdicts` for neutral captions. Use the source directly for an uncaptioned demo. Verified output shows the expectation, then the observation on a held frame, then the tally. Exit 1 indicates a failed or inconclusive verdict, failed stage, or runtime error. Exit 2 indicates invalid judgment or edit input.

### Expected errors

Use zero-based indices in the original marks arrays. For example, if the first failed request and first console entry both report the same intended rejection, include both references on the corresponding verdict.

```json
{
  "stage": 4,
  "verdict": "PASS",
  "observation": "Empty title rejected with HTTP 400 as required",
  "expected_errors": ["failed_requests:0", "console_errors:0"]
}
```

Match each entry to the specific action and contract. A status code alone cannot establish that two reports belong together. Valid sources are `failed_requests`, `console_errors`, and `page_errors`. Unknown or repeated references invalidate the input. The renderer preserves the marks, counts only uncited reports in `runtime_errors`, and lists their references in `unaccounted_errors`. A failed action or verdict still counts even when all reports are expected.

### Optional edits

A shot list uses playback order and source stage numbers. A verified edit includes each stage exactly once. Preserve causality and decisive evidence when cutting. Neutral edits can select or repeat stages.

```json
[
  {"stage":1,"trim_start":0.1,"hold":0.5,"focus":[0.2,0.4,0.5,0.15],
   "pan_from":[0.3,0.3],"zoom":1.25,"highlight":true,"dim":0.2}
]
```

`trim_start` and `trim_end` cut seconds from a stage. `hold` adds seconds on its last frame. `focus` gives left, top, width, and height as fractions of the full frame. The camera eases in and out, optionally panning from a normalized center. `dim` controls surrounding opacity from 0 to 1. A shot's `caption` overrides neutral chapter text only. Use `expectation` to clarify the same judged claim before the action. The single chip transitions from a blue play triangle to a green check, red cross, or amber question mark. Supply the observation without a status prefix. Render revisions from the original, never from a stamped copy.

Use H.264 MP4 for longer flows and looping GIF for micro-interactions up to five seconds.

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
