#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""End-to-end tests for record_app.py (raw verify, fail-to-pass, annotated MP4 and GIF)."""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "record_app.py"
PYTHON = "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3"

FIXTURE_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Verify App Test Fixture</title>
<style>
  body { font-family: -apple-system, sans-serif; background: #f8fafc; color: #0f172a; padding: 80px 48px; }
  .card { max-width: 520px; margin: 0 auto; background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; box-shadow: 0 4px 16px rgba(15,23,42,0.06); }
  h1 { margin: 0 0 12px; font-size: 20px; }
  .row { display: flex; gap: 10px; margin-top: 14px; }
  input { flex: 1; padding: 9px 12px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }
  button { padding: 9px 14px; border: 0; border-radius: 8px; background: #0f172a; color: #fff; font-weight: 600; cursor: pointer; position: relative; }
  button:hover { background: #1e293b; }
  .tip { display: none; position: absolute; bottom: 115%; left: 50%; transform: translateX(-50%); background: #0f172a; color: #f8fafc; padding: 4px 8px; border-radius: 6px; font-size: 12px; white-space: nowrap; }
  button:hover .tip { display: block; }
  #list { margin-top: 16px; padding: 0; list-style: none; }
  #list li { padding: 8px 10px; background: #f1f5f9; border-radius: 6px; margin-top: 6px; font-size: 14px; }
</style>
</head>
<body>
  <div class="card">
    <h1>Task Inbox</h1>
    <div class="row">
      <input id="task-input" placeholder="Add a task..." />
      <button id="add-btn">Add<span class="tip">Adds item to inbox</span></button>
    </div>
    <ul id="list"></ul>
  </div>
  <script>
    const input = document.getElementById('task-input');
    const btn = document.getElementById('add-btn');
    const list = document.getElementById('list');
    const add = () => {
      const v = input.value.trim();
      if (!v) return;
      const li = document.createElement('li');
      li.textContent = v;
      list.appendChild(li);
      input.value = '';
    };
    btn.addEventListener('click', add);
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') add(); });
  </script>
</body>
</html>
"""


def run_cli(plan: dict, out: Path | None, mode: str) -> subprocess.CompletedProcess:
    cmd = [PYTHON, str(SCRIPT), "--plan", "-", "--mode", mode]
    if out is not None:
        cmd.extend(["--out", str(out)])
    return subprocess.run(cmd, input=json.dumps(plan), text=True, capture_output=True)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="verify-app-test-") as td:
        tmp = Path(td)
        html = tmp / "fixture.html"
        html.write_text(FIXTURE_HTML)
        url = html.as_uri()

        # 1. Raw fail check: asserting missing text must return non-zero
        fail_plan = {
            "url": url,
            "viewport": [800, 500],
            "steps": [
                {"stage": "1/1 Expect missing item", "action": "assert_text", "selector": "#list", "contains": "NotThere", "timeout_ms": 500}
            ],
        }
        r_fail = run_cli(fail_plan, None, "raw")
        assert r_fail.returncode == 1, f"Expected exit 1 on failed assertion, got {r_fail.returncode}"
        assert json.loads(r_fail.stdout)["ok"] is False

        # 2. Raw pass check
        pass_plan = {
            "url": url,
            "viewport": [800, 500],
            "cursor_speed": 2.0,
            "steps": [
                {"stage": "1/3 Type task", "action": "type", "selector": "#task-input", "text": "Ship verify-app"},
                {"stage": "2/3 Hover and click Add", "action": "click", "selector": "#add-btn"},
                {"stage": "3/3 Confirm item added", "action": "assert_text", "selector": "#list li", "contains": "Ship verify-app"},
            ],
        }
        r_raw = run_cli(pass_plan, None, "raw")
        assert r_raw.returncode == 0, f"Raw pass failed: {r_raw.stderr}\n{r_raw.stdout}"
        assert json.loads(r_raw.stdout)["ok"] is True

        # 3. Annotated MP4 capture
        mp4 = tmp / "proof.mp4"
        r_mp4 = run_cli(pass_plan, mp4, "annotated")
        assert r_mp4.returncode == 0, f"MP4 capture failed: {r_mp4.stderr}\n{r_mp4.stdout}"
        assert mp4.exists() and mp4.stat().st_size > 10_000, "MP4 missing or too small"
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height", "-of", "json", str(mp4)],
            text=True, capture_output=True, check=True,
        )
        stream = json.loads(probe.stdout)["streams"][0]
        assert stream["codec_name"] == "h264", f"Unexpected codec: {stream}"
        assert stream["width"] == 800 and stream["height"] == 500

        # 4. Annotated GIF capture (short micro-interaction)
        gif = tmp / "hover.gif"
        gif_plan = {
            "url": url,
            "viewport": [800, 500],
            "cursor_speed": 2.0,
            "steps": [
                {"stage": "Hover Add button", "action": "move", "selector": "#add-btn", "hover_ms": 400},
            ],
        }
        r_gif = run_cli(gif_plan, gif, "annotated")
        assert r_gif.returncode == 0, f"GIF capture failed: {r_gif.stderr}\n{r_gif.stdout}"
        assert gif.exists() and gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a"), "Invalid GIF output"

    print("test_record_app: all 4 cases passed")


if __name__ == "__main__":
    main()
