#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""End-to-end tests for record_app.py (record raw/annotated, KeyCastr bezel, stamp verify/caption)."""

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


def run_cli(args: list[str], stdin_obj=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PYTHON, str(SCRIPT), *args],
        check=False,
        input=json.dumps(stdin_obj) if stdin_obj is not None else None,
        text=True,
        capture_output=True,
    )


def check_pill_transitions():
    from PIL import Image

    from record_app import draw_top_pill

    base = Image.new("RGB", (640, 180), "white")
    short = ("Read task", "running")
    long = ("A fresh GET returned the original title", "pass")
    widths = []
    for step in range(7):
        frame = draw_top_pill(base, long, short, step / 6)
        if step == 0:
            assert frame.tobytes() == draw_top_pill(base, short).tobytes()
        if step == 6:
            assert frame.tobytes() == draw_top_pill(base, long).tobytes()
        row = [x for x in range(640) if frame.getpixel((x, 29))[0] < 180]
        widths.append(max(row) - min(row))
        assert abs(min(row) + max(row) - 639) <= 1
        assert frame.crop((0, 55, 640, 180)).getextrema() == ((255, 255),) * 3
    assert widths == sorted(set(widths))
    # Same text and footprint, only the status glyph changes.
    icons = set()
    for status in ("running", "pass", "fail", "inconclusive"):
        frame = draw_top_pill(base, ("Read task", status))
        icons.add(frame.tobytes())
        assert (
            frame.crop((300, 0, 640, 180)).tobytes()
            == draw_top_pill(base, short).crop((300, 0, 640, 180)).tobytes()
        )
    assert len(icons) == 4


def main() -> None:
    check_pill_transitions()
    with tempfile.TemporaryDirectory(prefix="verify-app-test-") as td:
        tmp = Path(td)
        html = tmp / "fixture.html"
        html.write_text(FIXTURE_HTML)
        url = html.as_uri()

        plan = {
            "url": url,
            "viewport": [800, 500],
            "cursor_speed": 2.0,
            "steps": [
                {
                    "stage": "1/3 Type task",
                    "caption": "Type task",
                    "action": "type",
                    "selector": "#task-input",
                    "text": "Ship it",
                },
                {
                    "stage": "2/3 Submit with Enter",
                    "caption": "Submit via keyboard",
                    "action": "press",
                    "key": "Enter",
                },
                {
                    "stage": "3/3 Hover Add tooltip",
                    "caption": "Hover tooltip",
                    "action": "move",
                    "selector": "#add-btn",
                    "hover_ms": 400,
                },
            ],
        }

        # 1. Raw mode
        r_raw = run_cli(["record", "--plan", "-", "--mode", "raw"], plan)
        assert r_raw.returncode == 0, f"Raw failed: {r_raw.stderr}\n{r_raw.stdout}"
        assert json.loads(r_raw.stdout)["ok"] is True

        # 2. Annotated record (clean video + marks + KeyCastr bezel, zero top pill)
        raw_mp4 = tmp / "raw.mp4"
        marks = tmp / "marks.json"
        r_rec = run_cli(
            [
                "record",
                "--plan",
                "-",
                "--out",
                str(raw_mp4),
                "--marks",
                str(marks),
                "--mode",
                "annotated",
            ],
            plan,
        )
        assert r_rec.returncode == 0, f"Record failed: {r_rec.stderr}\n{r_rec.stdout}"
        assert raw_mp4.exists() and raw_mp4.stat().st_size > 10_000
        mdata = json.loads(marks.read_text())
        assert len(mdata["stages"]) == 3

        # 3. Stamp rejects missing verdicts with exit 2
        bad_out = tmp / "bad.mp4"
        r_bad = run_cli(
            [
                "stamp",
                "--in",
                str(raw_mp4),
                "--marks",
                str(marks),
                "--out",
                str(bad_out),
                "--verdicts",
                "-",
            ],
            [{"stage": 1, "verdict": "PASS"}],
        )
        assert r_bad.returncode == 2, (
            f"Expected exit 2 on missing verdicts, got {r_bad.returncode}"
        )

        # 4. Stamp with FAIL verdict returns exit 1 and writes valid MP4
        fail_out = tmp / "fail.mp4"
        r_fail = run_cli(
            [
                "stamp",
                "--in",
                str(raw_mp4),
                "--marks",
                str(marks),
                "--out",
                str(fail_out),
                "--verdicts",
                "-",
            ],
            [
                {"stage": 1, "verdict": "PASS"},
                {"stage": 2, "verdict": "FAIL", "reason": "Simulated visual fail"},
                {"stage": 3, "verdict": "PASS"},
            ],
        )
        assert r_fail.returncode == 1, (
            f"Expected exit 1 on FAIL verdict, got {r_fail.returncode}"
        )
        assert fail_out.exists() and fail_out.stat().st_size > 10_000

        # 5. Stamp with all PASS verdicts returns exit 0 and valid H.264 MP4
        pass_out = tmp / "verified.mp4"
        r_pass = run_cli(
            [
                "stamp",
                "--in",
                str(raw_mp4),
                "--marks",
                str(marks),
                "--out",
                str(pass_out),
                "--verdicts",
                "-",
            ],
            [
                {"stage": 1, "verdict": "PASS"},
                {"stage": 2, "verdict": "PASS"},
                {"stage": 3, "verdict": "PASS"},
            ],
        )
        assert r_pass.returncode == 0, (
            f"Verify stamp failed: {r_pass.stderr}\n{r_pass.stdout}"
        )
        probe = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=codec_name,width,height,duration",
                "-of",
                "json",
                str(pass_out),
            ],
            text=True,
            capture_output=True,
            check=True,
        )
        stream = json.loads(probe.stdout)["streams"][0]
        content_s = sum(s["end_s"] - s["start_s"] for s in mdata["stages"])
        assert abs(float(stream["duration"]) - (content_s + 3 * 1.2 + 1.5)) < 0.2
        assert (
            stream["codec_name"] == "h264"
            and stream["width"] == 800
            and stream["height"] == 500
        )

        # 6. Caption stamp (no verdicts) outputs valid GIF
        cap_gif = tmp / "caption.gif"
        r_cap = run_cli(
            [
                "stamp",
                "--in",
                str(raw_mp4),
                "--marks",
                str(marks),
                "--out",
                str(cap_gif),
            ]
        )
        assert r_cap.returncode == 0, (
            f"Caption GIF failed: {r_cap.stderr}\n{r_cap.stdout}"
        )
        assert cap_gif.exists() and cap_gif.read_bytes()[:6] in (b"GIF87a", b"GIF89a")

        # An actual request and the subsequent DOM observation belong to one claim.
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        from threading import Thread

        (tmp / "item.txt").write_text("Ship it")
        html.write_text(
            """<button onclick="fetch('/item.txt?private=secret').then(r=>r.text()).then(t=>document.querySelector('output').textContent=t)">Read</button><output></output>"""
        )
        handler = partial(SimpleHTTPRequestHandler, directory=td)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            grouped = {
                "url": f"http://127.0.0.1:{server.server_port}/fixture.html",
                "viewport": [376, 440],
                "stages": [
                    {
                        "name": "Read",
                        "expectation": "Is the title visible?",
                        "steps": [
                            {"action": "click", "selector": "button", "travel_ms": 400},
                            {"action": "wait", "ms": 150, "observe": "output"},
                        ],
                    }
                ],
            }
            try:
                recorded = run_cli(
                    [
                        "record",
                        "--plan",
                        "-",
                        "--out",
                        str(raw_mp4),
                        "--marks",
                        str(marks),
                    ],
                    grouped,
                )
            finally:
                server.shutdown()
                worker.join()
        assert recorded.returncode == 0, recorded.stderr
        data = json.loads(recorded.stdout)
        (stage,) = data["stages"]
        assert (
            len(stage["actions"]) == 2 and stage["actions"][-1]["detail"] == "Ship it"
        )
        (request,) = [e for e in data["network"] if e["path"] == "/item.txt"]
        assert request["id"] in stage["request_ids"] and request["status"] == 200
        assert (
            request["start_s"] <= request["response_s"]
            and "secret" not in recorded.stdout
        )
        edits = tmp / "edits.json"
        args = [
            "stamp",
            "--in",
            str(raw_mp4),
            "--marks",
            str(marks),
            "--out",
            str(pass_out),
            "--edits",
            str(edits),
            "--verdicts",
            "-",
        ]
        verdict = {
            "stage": 1,
            "verdict": "INCONCLUSIVE",
            "observation": "The title loaded but persistence is unknown",
        }
        payload = {"marks_sha256": data["marks_sha256"], "verdicts": [verdict]}
        edits.write_text(
            '[{"stage":1,"trim_start":0.1,"hold":0.3,"focus":[0,0,0.5,0.3],"zoom":1.3,"pan_from":[0.5,0.5],"highlight":true,"dim":0.25}]'
        )
        assert run_cli(args, {**payload, "marks_sha256": "other"}).returncode == 2
        assert (
            run_cli(args, {**payload, "verdicts": [verdict, verdict]}).returncode == 2
        )
        assert (
            run_cli(
                args, {**payload, "verdicts": [dict(verdict, observation="")]}
            ).returncode
            == 2
        )
        result = run_cli(args, payload)
        assert result.returncode == 1, (result.stdout, result.stderr)
        info = json.loads(result.stdout)
        assert info["inconclusive"] == 1 and info["failed"] == info["passed"] == 0
        # One deliberate rejection can appear in two independent logs.
        import hashlib

        evidence = json.loads(marks.read_text())
        evidence.update(failed_requests=["400 /todos/1"], console_errors=["HTTP 400"])
        verdict.update(verdict="PASS", observation="Empty title rejected with HTTP 400")
        refs = ["failed_requests:0", "console_errors:0"]

        def check_errors(expected, exit_code, remaining=None):
            marks.write_text(json.dumps(evidence))
            original = marks.read_bytes()
            payload["marks_sha256"] = hashlib.sha256(original).hexdigest()
            verdict["expected_errors"] = expected
            run = run_cli(args, payload)
            assert run.returncode == exit_code, (run.stdout, run.stderr)
            assert marks.read_bytes() == original
            if remaining is not None:
                report = json.loads(run.stdout)
                assert report["runtime_errors"] == remaining
                assert report["ok"] == (exit_code == 0)
                assert report["unaccounted_errors"] == sorted(
                    (
                        set(refs)
                        | ({"page_errors:0"} if evidence["page_errors"] else set())
                    )
                    - set(expected)
                )

        null_file = tmp / "null.json"
        null_file.write_text("null")
        assert run_cli([*args[:-1], str(null_file)]).returncode == 2
        check_errors([*refs, refs[0]], 2)
        check_errors(["page_errors:0"], 2)
        check_errors(["failed_requests:1"], 2)
        check_errors("failed_requests:0", 2)
        check_errors(refs, 0, 0)
        check_errors(refs[:1], 1, 1)
        evidence["page_errors"] = ["uncaught exception"]
        check_errors(refs, 1, 1)
        assert run_cli([*args, "--ignore-runtime-errors"], payload).returncode == 2

        edits.write_text('[{"stage":1,"trim_end":100}]')
        assert run_cli(args, payload).returncode == 2

        evidence["stages"][0]["action"] = "click"
        marks.write_text(json.dumps(evidence))
        edits.write_text('[{"stage":1}]')
        stale = run_cli(args, payload)
        assert stale.returncode == 2 and "marks_sha256" in stale.stdout

    print("test_record_app: legacy and grouped cases passed")


if __name__ == "__main__":
    main()
