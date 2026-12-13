#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Headless Playwright recorder and deterministic post-pass pill stamper.

Subcommands:
  record_app.py record --plan plan.json --out /tmp/raw.mp4 [--marks /tmp/raw.marks.json] [--mode annotated|raw]
  record_app.py stamp  --in /tmp/raw.mp4 --marks /tmp/raw.marks.json --out /tmp/verified.mp4 [--verdicts verdicts.json]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ghost_path import path as ghost_path
from key_bezel import Bezel, label as key_label
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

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
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": sid})
        except Exception:
            pass

    def start(self) -> None:
        self._active = True
        self.t0 = time.monotonic()
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "everyNthFrame": 1})

    def elapsed(self) -> float:
        return 0.0 if self.t0 is None else max(0.0, time.monotonic() - self.t0)

    def stop(self) -> None:
        if not self._active:
            return
        self._active = False
        try:
            self.cdp.send("Page.stopScreencast")
        except Exception:
            pass


def launch_chromium(p):
    try:
        return p.chromium.launch(headless=True)
    except Exception:
        cache_dir = Path.home() / "Library" / "Caches" / "ms-playwright"
        shells = sorted(cache_dir.glob("chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"), reverse=True)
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
        time.sleep(ms / 1000.0)
    return target


def composite_key_bezels(frames: list[tuple[Path, float]], key_events: list[tuple[float, str, bool]], frame_dir: Path) -> list[tuple[Path, float]]:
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


def encode_frames(frames: list[tuple[Path, float]], out_path: Path, frame_dir: Path, final_hold_s: float = 0.5) -> None:
    if not frames:
        raise RuntimeError("No frames captured during screencast")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    concat_file = frame_dir / "frames.txt"
    lines: list[str] = []
    for i, (fpath, ts) in enumerate(frames):
        if i + 1 < len(frames):
            dur = max(0.02, min(2.0, frames[i + 1][1] - ts))
        else:
            dur = final_hold_s
        lines.append(f"file '{fpath.as_posix()}'")
        lines.append(f"duration {dur:.4f}")
    lines.append(f"file '{frames[-1][0].as_posix()}'")
    concat_file.write_text("\n".join(lines) + "\n")

    ext = out_path.suffix.lower()
    if ext == ".gif":
        palette = frame_dir / "palette.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                "-vf", "fps=20,scale=iw:-1:flags=lanczos,palettegen=stats_mode=diff",
                str(palette),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-i", str(palette),
                "-lavfi", "fps=20,scale=iw:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                "-vsync", "vfr", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                "-preset", "veryfast", "-movflags", "+faststart",
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def run_record(plan: dict, out_path: Path | None, marks_path: Path | None, mode: str) -> dict:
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

            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "response",
                lambda resp: failed_requests.append(f"{resp.status} {resp.url}") if resp.status >= 400 else None,
            )

            page.goto(plan["url"], wait_until=plan.get("wait_until", "networkidle"))
            if annotated and out_path is not None:
                recorder = ScreencastRecorder(page, tmp_dir)
                recorder.start()
            cursor_pos = (float(vw) * 0.12, float(vh) * 0.82)
            if annotated:
                page.evaluate("([x, y]) => window.__verifyAppOverlay?.moveCursor(x, y)", list(cursor_pos))
                time.sleep(0.35)

            for idx, step in enumerate(plan.get("steps", []), start=1):
                action = step["action"]
                name = step.get("stage") or step.get("caption") or f"Step {idx}: {action}"
                caption = step.get("caption")
                start_s = recorder.elapsed() if recorder else 0.0
                ok = True
                detail = ""
                try:
                    if action == "wait":
                        time.sleep(step.get("ms", 800) / 1000.0)
                    elif action == "move":
                        target = resolve_target(page, step)
                        cursor_pos = move_pointer(page, cursor_pos, target, (vw, vh), annotated, step.get("travel_ms"))
                        if annotated:
                            time.sleep(step.get("hover_ms", 450) / 1000.0)
                    elif action == "click":
                        target = resolve_target(page, step)
                        cursor_pos = move_pointer(page, cursor_pos, target, (vw, vh), annotated, step.get("travel_ms"))
                        if annotated:
                            time.sleep(step.get("hover_ms", 320) / 1000.0)
                            page.evaluate("([x, y]) => window.__verifyAppOverlay?.clickRing(x, y)", list(target))
                        page.mouse.click(target[0], target[1])
                        if annotated:
                            time.sleep(step.get("hold_ms", 800) / 1000.0)
                    elif action == "type":
                        if "selector" in step or "xy" in step:
                            target = resolve_target(page, step)
                            cursor_pos = move_pointer(page, cursor_pos, target, (vw, vh), annotated, step.get("travel_ms"))
                            if annotated:
                                time.sleep(step.get("hover_ms", 250) / 1000.0)
                                page.evaluate("([x, y]) => window.__verifyAppOverlay?.clickRing(x, y)", list(target))
                            page.mouse.click(target[0], target[1])
                        text = step["text"]
                        delay_ms = step.get("delay_ms", 55 if annotated else 0)
                        for ch in text:
                            if recorder and step.get("key_badge", True):
                                display = "↩" if ch == "\n" else ("␣" if ch == " " else ch)
                                key_events.append((recorder.elapsed(), display, True))
                            page.keyboard.type(ch)
                            if delay_ms:
                                time.sleep(delay_ms / 1000.0)
                        if annotated:
                            time.sleep(step.get("hold_ms", 700) / 1000.0)
                    elif action == "press":
                        key = step["key"]
                        if recorder and step.get("key_badge", True):
                            key_events.append((recorder.elapsed(), key_label(key), len(key) == 1))
                        page.keyboard.press(key)
                        if annotated:
                            time.sleep(step.get("hold_ms", 700) / 1000.0)
                    elif action == "scroll":
                        delta_y = float(step.get("delta_y", 360))
                        steps_n = max(1, int(step.get("steps", 10 if annotated else 1)))
                        for _ in range(steps_n):
                            page.mouse.wheel(0, delta_y / steps_n)
                            if annotated:
                                time.sleep(0.03)
                        if annotated:
                            time.sleep(step.get("hold_ms", 650) / 1000.0)
                    elif action == "screenshot":
                        shot_out = Path(step["out"])
                        shot_out.parent.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(shot_out), full_page=bool(step.get("full_page", False)))
                        if annotated and "highlight" in step:
                            box = page.locator(step["highlight"]).first.bounding_box()
                            if box:
                                page.evaluate("(r) => window.__verifyAppOverlay?.highlightRect(r)", box)
                                ann_out = shot_out.with_name(shot_out.stem + ".annotated" + shot_out.suffix)
                                page.screenshot(path=str(ann_out), full_page=bool(step.get("full_page", False)))
                                page.evaluate("() => window.__verifyAppOverlay?.highlightRect(null)")
                    else:
                        raise ValueError(f"Unknown action: {action}")
                except Exception as exc:
                    ok = False
                    all_ok = False
                    detail = str(exc)

                end_s = recorder.elapsed() if recorder else 0.0
                stage_marks.append(
                    {
                        "stage": idx,
                        "name": name,
                        "caption": caption,
                        "action": action,
                        "start_s": round(start_s, 3),
                        "end_s": round(end_s, 3),
                        "ok": ok,
                        "detail": detail,
                    }
                )
                if not ok and step.get("stop_on_fail", True):
                    break

            duration_s = 0.0
            if annotated and out_path is not None and recorder is not None:
                time.sleep(0.45)
                duration_s = round(recorder.elapsed(), 3)
                recorder.stop()
            context.close()
            browser.close()

        if annotated and out_path is not None and recorder is not None:
            frames = composite_key_bezels(recorder.frames, key_events, tmp_dir)
            encode_frames(frames, out_path, tmp_dir)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    result = {
        "ok": all_ok and not page_errors,
        "mode": mode,
        "url": plan["url"],
        "viewport": [vw, vh],
        "out": str(out_path) if out_path else None,
        "duration_s": duration_s if annotated and out_path else 0.0,
        "stages": stage_marks,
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


def draw_top_pill(img: Image.Image, text: str, status: str | None) -> Image.Image:
    """Draw one crisp top-center pill onto an RGB image. status: None (neutral), 'running', 'pass', 'fail'."""
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font = _load_pill_font(15)
    prefix = "PASS  " if status == "pass" else ("FAIL  " if status == "fail" else "")
    full_text = prefix + text
    bbox = d.textbbox((0, 0), full_text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    dot_space = 18 if status is not None else 0
    pad_x = 16
    pad_y = 8
    pw = tw + dot_space + pad_x * 2
    ph = max(32, th + pad_y * 2)
    x0 = (img.width - pw) // 2
    y0 = 12
    x1 = x0 + pw
    y1 = y0 + ph

    d.rounded_rectangle(
        (x0, y0, x1, y1),
        radius=ph // 2,
        fill=(15, 23, 42, 224),
        outline=(148, 163, 184, 110),
        width=1,
    )
    tx = x0 + pad_x
    if status is not None:
        dot_color = (34, 197, 94, 255) if status == "pass" else ((239, 68, 68, 255) if status == "fail" else (56, 189, 248, 255))
        cy = (y0 + y1) // 2
        d.ellipse((tx, cy - 5, tx + 10, cy + 5), fill=dot_color)
        tx += dot_space

    d.text((tx, (y0 + y1) // 2), full_text, font=font, anchor="lm", fill=(248, 250, 252, 255))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def run_stamp(in_path: Path, marks_path: Path, out_path: Path, verdicts_raw: dict | list | None, ignore_runtime_errors: bool = False) -> dict:
    marks = json.loads(marks_path.read_text())
    stages = marks.get("stages", [])
    verdict_map: dict[int, dict] = {}
    verify_mode = verdicts_raw is not None

    if verify_mode:
        vlist = verdicts_raw["verdicts"] if isinstance(verdicts_raw, dict) else verdicts_raw
        for item in vlist:
            st = int(item["stage"])
            v = str(item["verdict"]).upper()
            if v not in ("PASS", "FAIL"):
                raise ValueError(f"Invalid verdict {v!r} for stage {st}; must be PASS or FAIL")
            verdict_map[st] = {"verdict": v, "reason": item.get("reason", "")}
        missing = [s["stage"] for s in stages if s["stage"] not in verdict_map]
        if missing:
            raise ValueError(f"Missing verdicts for stages: {missing}")

    fps = 20
    tmp_dir = Path(tempfile.mkdtemp(prefix="verify-stamp-"))
    try:
        dec_dir = tmp_dir / "dec"
        dec_dir.mkdir()
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(in_path), "-vf", f"fps={fps}", str(dec_dir / "f_%06d.png")],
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

        for idx, png in enumerate(raw_pngs):
            t_s = idx / fps
            img = Image.open(png).convert("RGB")
            active = None
            for st in stages:
                if st["start_s"] <= t_s <= st["end_s"] + 0.05:
                    active = st
                    break
            if active is None and stages and t_s > stages[-1]["end_s"]:
                active = stages[-1]

            if verify_mode and active is not None:
                st_num = active["stage"]
                dur = max(0.2, active["end_s"] - active["start_s"])
                flip_t = active["end_s"] - min(0.65, dur * 0.35)
                if t_s >= flip_t:
                    v = verdict_map[st_num]["verdict"].lower()
                    img = draw_top_pill(img, active["name"], v)
                else:
                    img = draw_top_pill(img, active["name"], "running")
            elif not verify_mode and active is not None and active.get("caption"):
                img = draw_top_pill(img, active["caption"], None)

            sp = stamped_dir / f"s_{idx:06d}.jpg"
            img.save(sp, quality=92)
            out_frames.append((sp, t_s))

        # Append deterministic summary hold in verify mode
        runtime_errs = len(marks.get("console_errors", [])) + len(marks.get("page_errors", [])) + len(marks.get("failed_requests", []))
        passed_n = sum(1 for v in verdict_map.values() if v["verdict"] == "PASS")
        failed_n = len(verdict_map) - passed_n
        if verify_mode:
            last_img = Image.open(raw_pngs[-1]).convert("RGB")
            if failed_n == 0 and (runtime_errs == 0 or ignore_runtime_errors):
                summary_text = f"{passed_n}/{len(verdict_map)} passed"
                summary_status = "pass"
            elif failed_n == 0:
                summary_text = f"{passed_n}/{len(verdict_map)} passed ({runtime_errs} runtime errors)"
                summary_status = "fail"
            else:
                summary_text = f"{passed_n}/{len(verdict_map)} passed, {failed_n} failed"
                summary_status = "fail"
            summary_img = draw_top_pill(last_img, summary_text, summary_status)
            sum_p = stamped_dir / "summary.jpg"
            summary_img.save(sum_p, quality=92)
            out_frames.append((sum_p, len(raw_pngs) / fps))
            encode_frames(out_frames, out_path, tmp_dir, final_hold_s=1.0)
        else:
            encode_frames(out_frames, out_path, tmp_dir, final_hold_s=0.5)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "ok": (failed_n == 0 and (runtime_errs == 0 or ignore_runtime_errors)) if verify_mode else True,
        "mode": "verify" if verify_mode else "caption",
        "out": str(out_path),
        "passed": passed_n if verify_mode else None,
        "failed": failed_n if verify_mode else None,
        "runtime_errors": runtime_errs,
    }


def main() -> int:
    # Support both `record_app.py record ...` and `record_app.py stamp ...`
    parser = argparse.ArgumentParser(description="Headless Playwright recorder and deterministic pill stamper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser("record", help="Run plan headlessly and record clean video + stage marks")
    p_rec.add_argument("--plan", required=True, help="Path to JSON plan file, or '-' for stdin")
    p_rec.add_argument("--out", help="Output .mp4 or .gif path (required for annotated video)")
    p_rec.add_argument("--marks", help="Output stage marks JSON path (default: <out>.marks.json)")
    p_rec.add_argument("--mode", choices=["annotated", "raw"], default="annotated")

    p_st = sub.add_parser("stamp", help="Composite neutral caption pills or judged PASS/FAIL pills onto clean video")
    p_st.add_argument("--in", dest="in_path", required=True, help="Clean input video from `record`")
    p_st.add_argument("--marks", required=True, help="Stage marks JSON from `record`")
    p_st.add_argument("--out", required=True, help="Output stamped .mp4 or .gif")
    p_st.add_argument("--verdicts", help="LM judge verdicts JSON path or '-' for stdin (omit for neutral caption mode)")
    p_st.add_argument("--ignore-runtime-errors", action="store_true")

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
    if args.verdicts:
        v_txt = sys.stdin.read() if args.verdicts == "-" else Path(args.verdicts).read_text()
        verdicts_raw = json.loads(v_txt)
    try:
        res = run_stamp(
            Path(args.in_path).resolve(),
            Path(args.marks).resolve(),
            Path(args.out).resolve(),
            verdicts_raw,
            ignore_runtime_errors=args.ignore_runtime_errors,
        )
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
