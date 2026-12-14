#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Headless Playwright recorder and deterministic post-pass pill stamper.

Subcommands:
  record_app.py record --plan plan.json --out /tmp/raw.mp4 [--marks /tmp/raw.marks.json] [--mode annotated|raw]
  record_app.py stamp  --in /tmp/raw.mp4 --marks /tmp/raw.marks.json --out /tmp/verified.mp4 [--verdicts verdicts.json]
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from contextlib import suppress

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from ghost_path import path as ghost_path
from key_bezel import Bezel
from key_bezel import label as key_label

# DOM overlay owns only in-page pointer, click rings, and screenshot highlight.
# Top pills are never baked during recording; they are composited once in `stamp`.
OVERLAY_INIT_SCRIPT = r"""
(() => {
  if (window.__verifyAppOverlay) return;

  const install = () => {
    if (document.getElementById('__verify-app-root')) return;
    const root = document.createElement('div');
    root.id = '__verify-app-root';
    Object.assign(root.style, {
      position: 'fixed',
      inset: '0',
      pointerEvents: 'none',
      zIndex: '2147483647',
      overflow: 'hidden',
    });

    const style = document.createElement('style');
    style.textContent = `
      @keyframes __va-ring {
        0% { width: 16px; height: 16px; opacity: 0.95; border-width: 2.5px; }
        100% { width: 48px; height: 48px; opacity: 0; border-width: 1.5px; }
      }
      #__va-cursor {
        position: fixed;
        top: 0;
        left: 0;
        width: 22px;
        height: 22px;
        transform: translate(-100px, -100px);
        filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.45));
      }
      #__va-highlight {
        position: fixed;
        display: none;
        border: 2.5px solid #f97316;
        border-radius: 6px;
        box-shadow: 0 0 0 3px rgba(249, 115, 22, 0.22);
      }
    `;
    root.appendChild(style);

    const hl = document.createElement('div');
    hl.id = '__va-highlight';
    root.appendChild(hl);

    const cursor = document.createElement('div');
    cursor.id = '__va-cursor';
    cursor.innerHTML = `
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none">
        <path d="M4 3L19 12.2L12.1 13.7L9.2 20.5L4 3Z"
              fill="#ffffff" stroke="#0f172a" stroke-width="1.8" stroke-linejoin="round"/>
      </svg>
    `;
    root.appendChild(cursor);

    (document.body || document.documentElement).appendChild(root);
  };

  window.__verifyAppOverlay = {
    ensure: install,
    moveCursor(x, y) {
      install();
      const el = document.getElementById('__va-cursor');
      if (el) el.style.transform = `translate(${x - 3}px, ${y - 2}px)`;
    },
    clickRing(x, y) {
      install();
      const root = document.getElementById('__verify-app-root');
      if (!root) return;
      const ring = document.createElement('div');
      Object.assign(ring.style, {
        position: 'fixed',
        left: `${x}px`,
        top: `${y}px`,
        transform: 'translate(-50%, -50%)',
        borderRadius: '999px',
        border: '2.5px solid #f97316',
        animation: '__va-ring 220ms ease-out forwards',
      });
      root.appendChild(ring);
      setTimeout(() => ring.remove(), 260);
    },
    highlightRect(rect) {
      install();
      const hl = document.getElementById('__va-highlight');
      if (!hl) return;
      if (!rect) {
        hl.style.display = 'none';
        return;
      }
      hl.style.display = 'block';
      hl.style.left = `${Math.max(0, rect.x - 4)}px`;
      hl.style.top = `${Math.max(0, rect.y - 4)}px`;
      hl.style.width = `${rect.width + 8}px`;
      hl.style.height = `${rect.height + 8}px`;
    },
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', install, { once: true });
  } else {
    install();
  }
})();
"""


class ScreencastRecorder:
    """Captures Chromium frames over CDP without Playwright's bundled ffmpeg."""

    def __init__(self, page, frame_dir: Path):
        self.frame_dir = frame_dir
        self.cdp = page.context.new_cdp_session(page)
        self.frames: list[tuple[Path, float]] = []
        self._active = False
        self.t0: float | None = None
        self.cdp.on("Page.screencastFrame", self._on_frame)

    def _on_frame(self, params: dict) -> None:
        if not self._active:
            return
        sid = params["sessionId"]
        now = time.monotonic()
        if self.t0 is None:
            self.t0 = now
        idx = len(self.frames)
        out = self.frame_dir / f"frame_{idx:06d}.jpg"
        out.write_bytes(base64.b64decode(params["data"]))
        self.frames.append((out, now - self.t0))
        with suppress(PlaywrightError):
            self.cdp.send("Page.screencastFrameAck", {"sessionId": sid})

    def start(self) -> None:
        self._active = True
        self.t0 = time.monotonic()
        self.cdp.send(
            "Page.startScreencast",
            {"format": "jpeg", "quality": 92, "everyNthFrame": 1},
        )

    def elapsed(self) -> float:
        return 0.0 if self.t0 is None else max(0.0, time.monotonic() - self.t0)

    def stop(self) -> None:
        if not self._active:
            return
        self._active = False
        with suppress(PlaywrightError):
            self.cdp.send("Page.stopScreencast")


def launch_chromium(p):
    try:
        return p.chromium.launch(headless=True)
    except PlaywrightError:
        cache_dir = Path.home() / "Library" / "Caches" / "ms-playwright"
        shells = sorted(
            cache_dir.glob(
                "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"
            ),
            reverse=True,
        )
        for exe in shells:
            if exe.is_file():
                return p.chromium.launch(headless=True, executable_path=str(exe))
        return p.chromium.launch(headless=True, channel="chrome")


def resolve_target(page, step: dict) -> tuple[float, float]:
    if "xy" in step:
        x, y = step["xy"]
        return float(x), float(y)
    selector = step["selector"]
    loc = page.locator(selector).first
    loc.wait_for(state="visible", timeout=step.get("timeout_ms", 10000))
    box = loc.bounding_box()
    if not box:
        raise RuntimeError(f"Element has no bounding box: {selector}")
    return box["x"] + box["width"] / 2.0, box["y"] + box["height"] / 2.0


def move_pointer(
    page,
    start: tuple[float, float],
    target: tuple[float, float],
    viewport: tuple[int, int],
    annotated: bool,
    total_ms: int | None = None,
) -> tuple[float, float]:
    if not annotated:
        page.mouse.move(target[0], target[1])
        return target
    pts, durs = ghost_path(start, target, viewport=viewport, total_ms=total_ms)
    for (x, y), ms in zip(pts[1:], durs):
        page.mouse.move(x, y)
        page.evaluate("([x, y]) => window.__verifyAppOverlay?.moveCursor(x, y)", [x, y])
        page.wait_for_timeout(ms)
    return target


def send_key(keyboard, key, recorder, events, *, typed=False):
    at = recorder.elapsed() if recorder else None
    if typed:
        keyboard.type(key)
        display = {"\n": "↩", " ": "␣"}.get(key, key)
    else:
        keyboard.press(key)
        display = key_label(key)
    if at is not None:
        events.append((at, display, typed or len(key) == 1))


def composite_key_bezels(
    frames: list[tuple[Path, float]],
    key_events: list[tuple[float, str, bool]],
    frame_dir: Path,
) -> list[tuple[Path, float]]:
    """Overlay authentic KeyCastr bottom-right bezels onto captured frames."""
    if not key_events:
        return frames
    bezel = Bezel()
    ev_idx = 0
    out_frames: list[tuple[Path, float]] = []
    for i, (fpath, ts_s) in enumerate(frames):
        ms = round(ts_s * 1000)
        while ev_idx < len(key_events) and round(key_events[ev_idx][0] * 1000) <= ms:
            ev_s, ev_text, ev_group = key_events[ev_idx]
            bezel.add(ev_text, round(ev_s * 1000), group=ev_group)
            ev_idx += 1
        active = any(0 <= ms - t < 2200 for _, t in bezel.rows)
        if not active:
            out_frames.append((fpath, ts_s))
            continue
        base = Image.open(fpath).convert("RGB")
        # Render single instant at `ms` using Bezel.frames
        rendered, _ = next(bezel.frames(base, ms, 1))
        out_p = frame_dir / f"bezel_{i:06d}.jpg"
        rendered.save(out_p, quality=92)
        out_frames.append((out_p, ts_s))
    return out_frames


def encode_frames(
    frames: list[tuple[Path, float]],
    out_path: Path,
    frame_dir: Path,
    final_hold_s: float = 0.5,
) -> None:
    if not frames:
        raise RuntimeError("No frames captured during screencast")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    concat_file = frame_dir / "frames.txt"
    lines: list[str] = []
    # The concat demuxer reads stills at 25 Hz. Quantize absolute boundaries
    # once so per-image duration rounding cannot accumulate across a take.
    count = 0
    for i, (fpath, ts) in enumerate(frames):
        end = frames[i + 1][1] if i + 1 < len(frames) else ts + final_hold_s
        boundary = round(end * 25)
        lines.extend([f"file '{fpath.as_posix()}'"] * (boundary - count))
        count = boundary
    concat_file.write_text("\n".join(lines) + "\n")

    ext = out_path.suffix.lower()
    if ext == ".gif":
        palette = frame_dir / "palette.png"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-vf",
                "fps=20,scale=iw:-1:flags=lanczos,palettegen=stats_mode=diff",
                str(palette),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-i",
                str(palette),
                "-lavfi",
                "fps=20,scale=iw:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "19",
                "-preset",
                "veryfast",
                "-movflags",
                "+faststart",
                "-vf",
                "fps=25,scale=trunc(iw/2)*2:trunc(ih/2)*2",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def stage_steps(plan):
    if "stages" not in plan:
        return [(i, {}, step) for i, step in enumerate(plan.get("steps", []), 1)]
    if "steps" in plan or not plan["stages"]:
        raise ValueError("Supply either steps or nonempty stages")
    steps = []
    for i, stage in enumerate(plan["stages"], 1):
        if not stage.get("steps") or not stage.get("name"):
            raise ValueError("Each stage needs a name and steps")
        steps.extend((i, stage, step) for step in stage["steps"])
    return steps


def run_record(
    plan: dict, out_path: Path | None, marks_path: Path | None, mode: str
) -> dict:
    steps = stage_steps(plan)
    if mode == "annotated" and out_path is None:
        raise ValueError("Annotated recording requires --out")
    if out_path and marks_path == out_path:
        raise ValueError("Video and marks require separate paths")
    annotated = mode == "annotated"
    viewport_list = plan.get("viewport", [1280, 800])
    vw, vh = int(viewport_list[0]), int(viewport_list[1])
    if "cursor_speed" in plan:
        os.environ["GIF_CURSOR_SPEED"] = str(plan["cursor_speed"])

    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []
    stage_marks: list[dict] = []
    key_events: list[tuple[float, str, bool]] = []
    all_ok = True

    tmp_dir = Path(tempfile.mkdtemp(prefix="verify-app-"))
    recorder: ScreencastRecorder | None = None
    try:
        with sync_playwright() as p:
            browser = launch_chromium(p)
            context = browser.new_context(viewport={"width": vw, "height": vh})
            if annotated:
                context.add_init_script(OVERLAY_INIT_SCRIPT)
            page = context.new_page()

            page.on(
                "console",
                lambda msg: (
                    console_errors.append(msg.text) if msg.type == "error" else None
                ),
            )
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            requests = {}
            network = []
            current_stage = None
            origin = time.monotonic()

            def elapsed():
                return round(
                    recorder.elapsed() if recorder else time.monotonic() - origin, 3
                )

            def on_request(req):
                if urlsplit(req.url).scheme not in ("http", "https"):
                    return
                event = {
                    "id": len(network) + 1,
                    "stage": current_stage,
                    "start_s": elapsed(),
                    "method": req.method,
                    "path": urlsplit(req.url).path,
                }
                requests[req] = event
                network.append(event)

            def on_response(resp):
                if resp.request in requests:
                    requests[resp.request].update(
                        status=resp.status, response_s=elapsed()
                    )
                if resp.status >= 400:
                    failed_requests.append(f"{resp.status} {urlsplit(resp.url).path}")

            def on_failure(req):
                if req in requests:
                    requests[req].update(error=req.failure, failure_s=elapsed())
                    failed_requests.append(f"{req.failure} {urlsplit(req.url).path}")

            page.on("request", on_request)
            page.on("response", on_response)
            page.on("requestfailed", on_failure)

            page.goto(plan["url"], wait_until=plan.get("wait_until", "networkidle"))
            if annotated and out_path is not None:
                recorder = ScreencastRecorder(page, tmp_dir)
                recorder.start()
                # Navigation events precede frame zero. Preserve negative offsets.
                offset = recorder.t0 - origin
                for event in network:
                    for key in ("start_s", "response_s", "failure_s"):
                        if key in event:
                            event[key] = round(event[key] - offset, 3)
            cursor_pos = (float(vw) * 0.12, float(vh) * 0.82)
            if annotated:
                page.evaluate(
                    "([x, y]) => window.__verifyAppOverlay?.moveCursor(x, y)",
                    list(cursor_pos),
                )
                page.wait_for_timeout(350)

            for idx, group, step in steps:
                current_stage = idx
                action = step["action"]
                name = (
                    step.get("stage") or step.get("caption") or f"Step {idx}: {action}"
                )
                caption = step.get("caption")
                start_s = elapsed()
                ok = True
                detail = ""
                try:
                    if action == "wait":
                        page.wait_for_timeout(step.get("ms", 800))
                    elif action == "move":
                        target = resolve_target(page, step)
                        cursor_pos = move_pointer(
                            page,
                            cursor_pos,
                            target,
                            (vw, vh),
                            annotated,
                            step.get("travel_ms"),
                        )
                        if annotated:
                            page.wait_for_timeout(step.get("hover_ms", 450))
                    elif action == "click":
                        target = resolve_target(page, step)
                        cursor_pos = move_pointer(
                            page,
                            cursor_pos,
                            target,
                            (vw, vh),
                            annotated,
                            step.get("travel_ms"),
                        )
                        if annotated:
                            page.wait_for_timeout(step.get("hover_ms", 320))
                            page.evaluate(
                                "([x, y]) => window.__verifyAppOverlay?.clickRing(x, y)",
                                list(target),
                            )
                        page.mouse.click(target[0], target[1])
                        if annotated:
                            page.wait_for_timeout(step.get("hold_ms", 800))
                    elif action == "type":
                        if "selector" in step or "xy" in step:
                            target = resolve_target(page, step)
                            cursor_pos = move_pointer(
                                page,
                                cursor_pos,
                                target,
                                (vw, vh),
                                annotated,
                                step.get("travel_ms"),
                            )
                            if annotated:
                                page.wait_for_timeout(step.get("hover_ms", 250))
                                page.evaluate(
                                    "([x, y]) => window.__verifyAppOverlay?.clickRing(x, y)",
                                    list(target),
                                )
                            page.mouse.click(target[0], target[1])
                        text = step["text"]
                        delay_ms = step.get("delay_ms", 55 if annotated else 0)
                        for ch in text:
                            send_key(
                                page.keyboard,
                                ch,
                                recorder if step.get("key_badge", True) else None,
                                key_events,
                                typed=True,
                            )
                            if delay_ms:
                                page.wait_for_timeout(delay_ms)
                        if annotated:
                            page.wait_for_timeout(step.get("hold_ms", 700))
                    elif action == "press":
                        key = step["key"]
                        send_key(
                            page.keyboard,
                            key,
                            recorder if step.get("key_badge", True) else None,
                            key_events,
                            typed=False,
                        )
                        if annotated:
                            page.wait_for_timeout(step.get("hold_ms", 700))
                    elif action == "scroll":
                        delta_y = float(step.get("delta_y", 360))
                        steps_n = max(1, int(step.get("steps", 10 if annotated else 1)))
                        for _ in range(steps_n):
                            page.mouse.wheel(0, delta_y / steps_n)
                            if annotated:
                                page.wait_for_timeout(30)
                        if annotated:
                            page.wait_for_timeout(step.get("hold_ms", 650))
                    elif action == "screenshot":
                        shot_out = Path(step["out"])
                        shot_out.parent.mkdir(parents=True, exist_ok=True)
                        page.screenshot(
                            path=str(shot_out),
                            full_page=bool(step.get("full_page", False)),
                        )
                        if annotated and "highlight" in step:
                            box = page.locator(step["highlight"]).first.bounding_box()
                            if box:
                                page.evaluate(
                                    "(r) => window.__verifyAppOverlay?.highlightRect(r)",
                                    box,
                                )
                                ann_out = shot_out.with_name(
                                    shot_out.stem + ".annotated" + shot_out.suffix
                                )
                                page.screenshot(
                                    path=str(ann_out),
                                    full_page=bool(step.get("full_page", False)),
                                )
                                page.evaluate(
                                    "() => window.__verifyAppOverlay?.highlightRect(null)"
                                )
                    else:
                        raise ValueError(f"Unknown action: {action}")
                    if step.get("observe"):
                        detail = page.locator(step["observe"]).inner_text(timeout=3000)
                except (
                    PlaywrightError,
                    OSError,
                    ValueError,
                    TypeError,
                    KeyError,
                ) as exc:
                    ok = False
                    all_ok = False
                    detail = str(exc)

                if len(stage_marks) < idx:
                    stage_marks.append(
                        {
                            "stage": idx,
                            "name": group.get("name", name),
                            "caption": group.get("caption", caption),
                            "expectation": group.get(
                                "expectation", step.get("expectation")
                            ),
                            "start_s": start_s,
                            "ok": True,
                            "actions": [],
                        }
                    )
                stage = stage_marks[-1]
                stage["end_s"] = elapsed()
                stage["ok"] &= ok
                stage["actions"].append(
                    {
                        "action": action,
                        "start_s": start_s,
                        "end_s": stage["end_s"],
                        "ok": ok,
                        "detail": detail,
                    }
                )
                if not group:
                    stage.update(action=action, detail=detail)
                if not ok and step.get("stop_on_fail", True):
                    break

            duration_s = 0.0
            if annotated and out_path is not None and recorder is not None:
                page.wait_for_timeout(450)
                duration_s = round(recorder.elapsed(), 3)
                recorder.stop()
                if stage_marks:
                    stage_marks[-1]["end_s"] = duration_s
            context.close()
            browser.close()

        if annotated and out_path is not None and recorder is not None:
            if recorder.frames:
                recorder.frames[0] = (recorder.frames[0][0], 0.0)
                recorder.frames.append((recorder.frames[-1][0], duration_s))
            frames = composite_key_bezels(recorder.frames, key_events, tmp_dir)
            encode_frames(frames, out_path, tmp_dir)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    for stage in stage_marks:
        stage["request_ids"] = [
            e["id"] for e in network if e["stage"] == stage["stage"]
        ]
    result = {
        "ok": all_ok and not page_errors,
        "mode": mode,
        "url": plan["url"],
        "viewport": [vw, vh],
        "out": str(out_path) if out_path else None,
        "duration_s": duration_s if annotated and out_path else 0.0,
        "stages": stage_marks,
        "network": network,
        "video_sha256": fingerprint(out_path) if annotated else None,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
    }
    if marks_path is None and out_path is not None:
        marks_path = out_path.with_suffix(out_path.suffix + ".marks.json")
    if marks_path is not None:
        marks_path.parent.mkdir(parents=True, exist_ok=True)
        marks_path.write_text(json.dumps(result, indent=2) + "\n")
        result["marks"] = str(marks_path)
        result["marks_sha256"] = fingerprint(marks_path)
    return result


def _load_pill_font(size: int = 15):
    for cand in (
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(cand, size)
        except OSError:
            continue
    return ImageFont.load_default()


@lru_cache(maxsize=32)
def pill_content(width, text, status):
    """Transparent, supersampled foreground with room for one status symbol."""
    font = _load_pill_font(45)
    limit = (width - 70) * 3
    lines = [""]
    for word in text.split():
        candidate = (lines[-1] + " " + word).strip()
        if font.getlength(candidate) > limit:
            lines.append(word)
        else:
            lines[-1] = candidate
    text = "\n".join(lines)
    bounds = ImageDraw.Draw(Image.new("L", (1, 1))).multiline_textbbox(
        (0, 0), text, font=font
    )
    left, top, right, bottom = bounds
    if right - left > limit or not text:
        raise ValueError("Shorten the chip text to fit this viewport")
    tx = 110 if status else 46
    layer = Image.new("RGBA", (tx + right - left + 46, max(104, bottom - top + 54)))
    d = ImageDraw.Draw(layer)
    y = layer.height // 2
    d.multiline_text(
        (tx - left, y - (bottom + top) // 2), text, font=font, fill="white"
    )
    if status == "running":
        d.polygon([(46, y - 19), (46, y + 19), (79, y)], fill="#75baff")
    elif status == "pass":
        d.line(
            [(39, y), (54, y + 15), (82, y - 16)],
            fill="#56e5a3",
            width=8,
            joint="curve",
        )
    elif status == "fail":
        for side in (-16, 16):
            d.line([(60 - side, y - 16), (60 + side, y + 16)], fill="#ff7777", width=8)
    elif status == "inconclusive":
        d.text(
            (60, y),
            "?",
            font=_load_pill_font(53),
            anchor="mm",
            fill="#ffc457",
            stroke_width=1,
        )
    return layer


def draw_top_pill(img, current, previous=None, progress=1.0):
    """Resize one background and crossfade its contents on the source clock."""
    if not current:
        return img
    new = pill_content(img.width, *current)
    old = pill_content(img.width, *previous) if previous and progress < 1 else new
    t = progress**2 * (3 - 2 * progress)
    w, h = (round(a + (b - a) * t) for a, b in zip(old.size, new.size))
    if h > (img.height - 24) * 3:
        raise ValueError("Shorten the chip text to fit this viewport")
    layer = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=min(54, h // 2),
        fill=(13, 19, 29, 228),
        outline=(255, 255, 255, 65),
        width=2,
    )
    if old is new:
        layer.alpha_composite(new)
    else:
        # Offset the two baselines during the dissolve to keep words distinct.
        for content, weight, dy in ((old, 1 - t, -t), (new, t, 1 - t)):
            scale = min(1, w / content.width, h / content.height)
            foreground = content.resize(
                (round(content.width * scale), max(1, round(content.height * scale))),
                Image.Resampling.LANCZOS,
            )
            foreground.putalpha(
                foreground.getchannel("A").point(
                    lambda v, opacity=weight**2: v * opacity
                )
            )
            layer.alpha_composite(
                foreground,
                (
                    (w - foreground.width) // 2,
                    (h - foreground.height) // 2 + round(30 * dy * scale),
                ),
            )
    pill = layer.resize((round(w / 3), round(h / 3)), Image.Resampling.LANCZOS)
    out = img.copy()
    out.paste(pill, ((img.width - pill.width) // 2, 12), pill)
    return out


def camera(img, shot, progress):
    if "focus" not in shot:
        return img
    x, y, w, h = shot["focus"]
    if not (0 <= x < x + w <= 1 and 0 <= y < y + h <= 1):
        raise ValueError("focus must be a normalized rectangle")
    a = min(1, 5 * progress, 5 * (1 - progress))
    a = a * a * (3 - 2 * a)
    W, H = img.size
    if shot.get("highlight") or shot.get("dim"):
        overlay = Image.new(
            "RGBA", img.size, (0, 0, 0, int(255 * a * shot.get("dim", 0)))
        )
        ImageDraw.Draw(overlay).rounded_rectangle(
            (x * W, y * H, (x + w) * W, (y + h) * H),
            radius=9,
            fill=(0, 0, 0, 0),
            outline=(14, 165, 233, int(255 * a)) if shot.get("highlight") else None,
            width=3,
        )
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    zoom = shot.get("zoom", 1)
    if zoom > 1 and a:
        scale = 1 / (1 + (zoom - 1) * a)
        cx, cy = shot.get("pan_from", [x + w / 2, y + h / 2])
        cx += (x + w / 2 - cx) * progress
        cy += (y + h / 2 - cy) * progress
        left = max(0, min(1 - scale, cx - scale / 2))
        top = max(0, min(1 - scale, cy - scale / 2))
        img = img.resize(
            img.size,
            Image.Resampling.BICUBIC,
            box=(
                left * W,
                top * H,
                min(W, (left + scale) * W),
                min(H, (top + scale) * H),
            ),
        )
    return img


def shots_for(stages, edits, verify):
    lookup = {s["stage"]: s for s in stages}
    if not lookup or len(lookup) != len(stages):
        raise ValueError("Expected unique, nonempty stages")
    shots = edits if edits is not None else [{"stage": i} for i in lookup]
    if (
        not isinstance(shots, list)
        or not shots
        or any(not isinstance(s, dict) or s.get("stage") not in lookup for s in shots)
    ):
        raise ValueError("Expected a list of shots with known stage numbers")
    if verify and sorted(s["stage"] for s in shots) != sorted(lookup):
        raise ValueError("Include each judged stage once")
    for shot in shots:
        stage = lookup[shot["stage"]]
        start = stage["start_s"] + shot.get("trim_start", 0)
        end = stage["end_s"] - shot.get("trim_end", 0)
        if not stage["start_s"] <= start <= end <= stage["end_s"]:
            raise ValueError("Invalid trim")
        if (
            not 0 <= shot.get("dim", 0) <= 1
            or not 1 <= shot.get("zoom", 1) <= 10
            or not 0 <= shot.get("hold", 0) <= 60
        ):
            raise ValueError("Invalid dim, zoom or hold")
        if (
            any(k in shot for k in ("zoom", "dim", "highlight", "pan_from"))
            and "focus" not in shot
        ):
            raise ValueError("Camera effects require focus")
        yield stage, shot, start, end


def run_stamp(
    in_path: Path,
    marks_path: Path,
    out_path: Path,
    verdicts_raw: dict | list | None,
    *,
    edits=None,
) -> dict:
    marks = json.loads(marks_path.read_text())
    if out_path in (in_path, marks_path):
        raise ValueError("Keep the source footage and marks intact")
    if marks.get("video_sha256") and fingerprint(in_path) != marks["video_sha256"]:
        raise ValueError("Source does not match recording marks")
    stages = marks.get("stages", [])
    verdict_map: dict[int, dict] = {}
    verify_mode = verdicts_raw is not None

    unaccounted = {
        f"{kind}:{index}"
        for kind in ("console_errors", "page_errors", "failed_requests")
        for index in range(len(marks.get(kind, [])))
    }
    shots = list(shots_for(stages, edits, verify_mode))
    if verify_mode:
        grouped = any("actions" in stage and "action" not in stage for stage in stages)
        vlist = (
            verdicts_raw["verdicts"] if isinstance(verdicts_raw, dict) else verdicts_raw
        )
        # Positional references are meaningful only for this exact marks file.
        if (grouped or any("expected_errors" in item for item in vlist)) and (
            not isinstance(verdicts_raw, dict)
            or verdicts_raw.get("marks_sha256") != fingerprint(marks_path)
        ):
            raise ValueError(
                "Grouped verdicts and error references require matching marks_sha256"
            )
        for item in vlist:
            st = int(item["stage"])
            v = str(item["verdict"]).upper()
            if st in verdict_map or st not in {s["stage"] for s in stages}:
                raise ValueError("Duplicate or unknown verdict stage")
            if v not in ("PASS", "FAIL", "INCONCLUSIVE"):
                raise ValueError(
                    f"Invalid verdict {v!r} for stage {st}; expected PASS, FAIL or INCONCLUSIVE"
                )
            refs = item.get("expected_errors", [])
            if not isinstance(refs, list):
                raise TypeError("expected_errors must be a list of error references")
            observation = item.get("observation")
            if (grouped or refs) and (
                not isinstance(observation, str) or not observation.strip()
            ):
                raise ValueError(f"Stage {st} requires an observation")
            for ref in refs:
                if not isinstance(ref, str) or ref not in unaccounted:
                    raise ValueError(
                        f"Unknown or repeated error reference {ref!r} for stage {st}"
                    )
                unaccounted.remove(ref)
            verdict_map[st] = {**item, "verdict": v}
        missing = [s["stage"] for s in stages if s["stage"] not in verdict_map]
        if missing:
            raise ValueError(f"Missing verdicts for stages: {missing}")

    runtime_errs = len(unaccounted)
    fps = 20
    tmp_dir = Path(tempfile.mkdtemp(prefix="verify-stamp-"))
    try:
        dec_dir = tmp_dir / "dec"
        dec_dir.mkdir()
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(in_path),
                "-vf",
                f"fps={fps}",
                str(dec_dir / "f_%06d.png"),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        raw_pngs = sorted(dec_dir.glob("f_*.png"))
        if not raw_pngs:
            raise RuntimeError(f"No frames decoded from {in_path}")

        stamped_dir = tmp_dir / "stamped"
        stamped_dir.mkdir()
        out_frames: list[tuple[Path, float]] = []

        previous = None
        transition_frames = round(0.3 * fps)

        def emit(frame, chip, elapsed_frames, duration_frames=transition_frames):
            progress = min(1, (elapsed_frames + 1) / duration_frames)
            sp = stamped_dir / f"s_{len(out_frames):06d}.jpg"
            draw_top_pill(frame, chip, previous, progress).save(sp, quality=92)
            out_frames.append((sp, clock + elapsed_frames / fps))

        clock = 0.0
        for stage, shot, start, end in shots:
            first = round(start * fps)
            last = max(first, round(end * fps) - 1)
            if first >= len(raw_pngs) or last > len(raw_pngs) + 1:
                raise ValueError("Stage outside source footage")
            last = min(len(raw_pngs) - 1, last)
            verdict = verdict_map.get(stage["stage"])
            caption = (
                (shot.get("expectation") or stage.get("expectation") or stage["name"])
                if verdict
                else shot.get("caption", stage.get("caption"))
            )
            chip = (caption, "running" if verdict else None) if caption else None
            count = last - first + 1
            for idx in range(first, last + 1):
                base = Image.open(raw_pngs[idx]).convert("RGB")
                img = camera(base, shot, (idx - first) / max(1, last - first))
                emit(img, chip, idx - first, min(transition_frames, count))
            previous = chip
            clock += count / fps
            if verdict:
                status = verdict["verdict"].lower()
                label = (
                    verdict.get("observation") or verdict.get("reason") or stage["name"]
                )
                for frame in range(transition_frames):
                    emit(base, (label, status), frame)
                previous = (label, status)
                clock += 1.2
            clock += shot.get("hold", 0)

        passed_n = sum(v["verdict"] == "PASS" for v in verdict_map.values())
        failed_n = sum(v["verdict"] == "FAIL" for v in verdict_map.values())
        uncertain = len(verdict_map) - passed_n - failed_n
        incomplete = any(s.get("ok") is False for s in stages)
        ok = not (failed_n or uncertain or incomplete or runtime_errs)
        if verify_mode:
            summary_text = f"{passed_n}/{len(verdict_map)} passed"
            if failed_n:
                summary_text += f", {failed_n} failed"
            if uncertain:
                summary_text += f", {uncertain} inconclusive"
            if incomplete:
                summary_text += ", action failed"
            if runtime_errs:
                summary_text += (
                    f", {runtime_errs} runtime error{'s' if runtime_errs != 1 else ''}"
                )
            summary_status = (
                "pass"
                if ok
                else ("inconclusive" if uncertain and not failed_n else "fail")
            )
            for frame in range(transition_frames):
                emit(base, (summary_text, summary_status), frame)
            encode_frames(
                out_frames,
                out_path,
                tmp_dir,
                final_hold_s=1.5 - (transition_frames - 1) / fps,
            )
        else:
            encode_frames(
                out_frames, out_path, tmp_dir, final_hold_s=0.5 + shot.get("hold", 0)
            )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "ok": ok if verify_mode else True,
        "mode": "verify" if verify_mode else "caption",
        "out": str(out_path),
        "passed": passed_n if verify_mode else None,
        "failed": failed_n if verify_mode else None,
        "inconclusive": uncertain if verify_mode else None,
        "runtime_errors": runtime_errs,
        "unaccounted_errors": sorted(unaccounted),
    }


def main() -> int:
    # Support both `record_app.py record ...` and `record_app.py stamp ...`
    parser = argparse.ArgumentParser(
        description="Headless Playwright recorder and deterministic pill stamper"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser(
        "record", help="Run plan headlessly and record clean video + stage marks"
    )
    p_rec.add_argument(
        "--plan", required=True, help="Path to JSON plan file, or '-' for stdin"
    )
    p_rec.add_argument(
        "--out", help="Output .mp4 or .gif path (required for annotated video)"
    )
    p_rec.add_argument(
        "--marks", help="Output stage marks JSON path (default: <out>.marks.json)"
    )
    p_rec.add_argument("--mode", choices=["annotated", "raw"], default="annotated")

    p_st = sub.add_parser(
        "stamp",
        help="Composite neutral caption pills or judged PASS/FAIL pills onto clean video",
    )
    p_st.add_argument(
        "--in", dest="in_path", required=True, help="Clean input video from `record`"
    )
    p_st.add_argument("--marks", required=True, help="Stage marks JSON from `record`")
    p_st.add_argument("--out", required=True, help="Output stamped .mp4 or .gif")
    p_st.add_argument(
        "--verdicts",
        help="LM judge verdicts JSON path or '-' for stdin (omit for neutral caption mode)",
    )
    p_st.add_argument("--edits", help="JSON shot list in playback order")

    args = parser.parse_args()
    if args.cmd == "record":
        raw_plan = sys.stdin.read() if args.plan == "-" else Path(args.plan).read_text()
        plan = json.loads(raw_plan)
        out_path = Path(args.out).resolve() if args.out else None
        marks_path = Path(args.marks).resolve() if args.marks else None
        res = run_record(plan, out_path, marks_path, args.mode)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    verdicts_raw = None
    try:
        if args.verdicts is not None:
            v_txt = (
                sys.stdin.read()
                if args.verdicts == "-"
                else Path(args.verdicts).read_text()
            )
            verdicts_raw = json.loads(v_txt)
            if not isinstance(verdicts_raw, (dict, list)):
                raise ValueError("Expected a verdict object or list")
        res = run_stamp(
            Path(args.in_path).resolve(),
            Path(args.marks).resolve(),
            Path(args.out).resolve(),
            verdicts_raw,
            edits=json.loads(Path(args.edits).read_text()) if args.edits else None,
        )
    except (ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
