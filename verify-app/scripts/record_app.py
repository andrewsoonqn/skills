#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Headless Playwright app runner with raw verification and annotated MP4/GIF capture.

Usage:
  record_app.py --plan plan.json --out /tmp/proof.mp4 [--mode annotated|raw]
  record_app.py --plan - --out /tmp/proof.gif < plan.json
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
from playwright.sync_api import sync_playwright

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
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    });

    const style = document.createElement('style');
    style.textContent = `
      @keyframes __va-ring {
        0% { width: 16px; height: 16px; opacity: 0.95; border-width: 2.5px; }
        100% { width: 48px; height: 48px; opacity: 0; border-width: 1.5px; }
      }
      #__va-pill {
        position: fixed;
        top: 12px;
        left: 50%;
        transform: translateX(-50%);
        display: none;
        align-items: center;
        gap: 8px;
        padding: 6px 12px;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.88);
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.35);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.28);
        font-size: 13px;
        font-weight: 500;
        letter-spacing: 0.01em;
        backdrop-filter: blur(8px);
        white-space: nowrap;
      }
      #__va-pill-dot {
        width: 9px;
        height: 9px;
        border-radius: 999px;
        background: #38bdf8;
        flex-shrink: 0;
      }
      #__va-keys {
        position: fixed;
        bottom: 18px;
        left: 50%;
        transform: translateX(-50%);
        display: none;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        border-radius: 10px;
        background: rgba(15, 23, 42, 0.9);
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.4);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        font-size: 14px;
        font-weight: 600;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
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

    const pill = document.createElement('div');
    pill.id = '__va-pill';
    pill.innerHTML = '<span id="__va-pill-dot"></span><span id="__va-pill-text"></span>';
    root.appendChild(pill);

    const keys = document.createElement('div');
    keys.id = '__va-keys';
    root.appendChild(keys);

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

  let keyTimer = null;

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
    setPill(text, status) {
      install();
      const pill = document.getElementById('__va-pill');
      const dot = document.getElementById('__va-pill-dot');
      const label = document.getElementById('__va-pill-text');
      if (!pill || !dot || !label) return;
      if (!text) {
        pill.style.display = 'none';
        return;
      }
      pill.style.display = 'inline-flex';
      const prefix = status === 'pass' ? 'PASS  ' : status === 'fail' ? 'FAIL  ' : '';
      label.textContent = prefix + text;
      dot.style.background =
        status === 'pass' ? '#22c55e' : status === 'fail' ? '#ef4444' : '#38bdf8';
    },
    showKeys(label, durationMs = 950) {
      install();
      const keys = document.getElementById('__va-keys');
      if (!keys) return;
      keys.textContent = label;
      keys.style.display = 'inline-flex';
      if (keyTimer) clearTimeout(keyTimer);
      keyTimer = setTimeout(() => {
        keys.style.display = 'none';
      }, durationMs);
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

KEY_LABELS = {
    "Meta": "Cmd",
    "Control": "Ctrl",
    "Alt": "Opt",
    "Shift": "Shift",
    "Enter": "Enter",
    "Escape": "Esc",
    "Backspace": "Backspace",
    "Tab": "Tab",
    "ArrowUp": "Up",
    "ArrowDown": "Down",
    "ArrowLeft": "Left",
    "ArrowRight": "Right",
    " ": "Space",
}


def format_key_label(key: str) -> str:
    parts = [KEY_LABELS.get(p, p.upper() if len(p) == 1 else p) for p in key.split("+")]
    return " + ".join(parts)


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


def move_pointer(page, start: tuple[float, float], target: tuple[float, float], viewport: tuple[int, int], annotated: bool, total_ms: int | None = None) -> tuple[float, float]:
    if not annotated:
        page.mouse.move(target[0], target[1])
        return target
    pts, durs = ghost_path(start, target, viewport=viewport, total_ms=total_ms)
    for (x, y), ms in zip(pts[1:], durs):
        page.mouse.move(x, y)
        page.evaluate("([x, y]) => window.__verifyAppOverlay?.moveCursor(x, y)", [x, y])
        time.sleep(ms / 1000.0)
    return target


class ScreencastRecorder:
    """Captures lossless/high-quality Chromium frames over CDP without Playwright's bundled ffmpeg."""

    def __init__(self, page, frame_dir: Path):
        self.frame_dir = frame_dir
        self.cdp = page.context.new_cdp_session(page)
        self.frames: list[tuple[Path, float]] = []
        self._active = False
        self.cdp.on("Page.screencastFrame", self._on_frame)

    def _on_frame(self, params: dict) -> None:
        if not self._active:
            return
        sid = params["sessionId"]
        ts = float(params.get("metadata", {}).get("timestamp") or time.monotonic())
        idx = len(self.frames)
        out = self.frame_dir / f"frame_{idx:06d}.jpg"
        out.write_bytes(base64.b64decode(params["data"]))
        self.frames.append((out, ts))
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": sid})
        except Exception:
            pass

    def start(self) -> None:
        self._active = True
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "everyNthFrame": 1})

    def stop(self) -> None:
        if not self._active:
            return
        self._active = False
        try:
            self.cdp.send("Page.stopScreencast")
        except Exception:
            pass


def encode_frames(frames: list[tuple[Path, float]], out_path: Path, frame_dir: Path) -> None:
    if not frames:
        raise RuntimeError("No frames captured during screencast")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    concat_file = frame_dir / "frames.txt"
    lines: list[str] = []
    for i, (fpath, ts) in enumerate(frames):
        if i + 1 < len(frames):
            dur = max(0.02, min(2.0, frames[i + 1][1] - ts))
        else:
            dur = 0.5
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


def launch_chromium(p):
    """Launch Playwright Chromium, falling back to any cached headless shell or system Chrome."""
    try:
        return p.chromium.launch(headless=True)
    except Exception:
        cache_dir = Path.home() / "Library" / "Caches" / "ms-playwright"
        shells = sorted(cache_dir.glob("chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"), reverse=True)
        for exe in shells:
            if exe.is_file():
                return p.chromium.launch(headless=True, executable_path=str(exe))
        return p.chromium.launch(headless=True, channel="chrome")


def run_plan(plan: dict, out_path: Path | None, mode: str) -> dict:
    annotated = mode == "annotated"
    viewport_list = plan.get("viewport", [1280, 800])
    vw, vh = int(viewport_list[0]), int(viewport_list[1])
    if "cursor_speed" in plan:
        os.environ["GIF_CURSOR_SPEED"] = str(plan["cursor_speed"])

    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []
    step_results: list[dict] = []
    all_passed = True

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
                stage = step.get("stage", f"Step {idx}: {action}")
                status = step.get("status", "running")
                if annotated:
                    page.evaluate("([t, s]) => window.__verifyAppOverlay?.setPill(t, s)", [stage, status])

                passed = True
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
                        if annotated and step.get("key_badge", True):
                            page.evaluate("([t]) => window.__verifyAppOverlay?.showKeys(t, 1200)", [f'Type: "{text}"'])
                        page.keyboard.type(text, delay=step.get("delay_ms", 55 if annotated else 0))
                        if annotated:
                            time.sleep(step.get("hold_ms", 700) / 1000.0)
                    elif action == "press":
                        key = step["key"]
                        if annotated:
                            page.evaluate("([t]) => window.__verifyAppOverlay?.showKeys(t, 950)", [format_key_label(key)])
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
                    elif action == "assert_visible":
                        loc = page.locator(step["selector"]).first
                        loc.wait_for(state="visible", timeout=step.get("timeout_ms", 5000))
                        detail = f"visible: {step['selector']}"
                    elif action == "assert_text":
                        loc = page.locator(step["selector"]).first
                        loc.wait_for(state="visible", timeout=step.get("timeout_ms", 5000))
                        actual = loc.inner_text()
                        expected = step["contains"]
                        if expected not in actual:
                            passed = False
                            detail = f"expected {expected!r} in {actual!r}"
                        else:
                            detail = f"matched {expected!r}"
                    else:
                        raise ValueError(f"Unknown action: {action}")
                except Exception as exc:
                    passed = False
                    detail = str(exc)

                if not passed:
                    all_passed = False
                final_status = "fail" if not passed else ("pass" if action.startswith("assert_") or step.get("status") == "pass" else status)
                if annotated:
                    page.evaluate("([t, s]) => window.__verifyAppOverlay?.setPill(t, s)", [stage, final_status])
                    if action.startswith("assert_") or not passed:
                        time.sleep(step.get("hold_ms", 900) / 1000.0)

                step_results.append({"step": idx, "stage": stage, "action": action, "passed": passed, "detail": detail})
                if not passed and step.get("stop_on_fail", True):
                    break

            if annotated and out_path is not None:
                final_label = plan.get("final_pill") or ("All checks passed" if all_passed else "Check failed")
                page.evaluate(
                    "([t, s]) => window.__verifyAppOverlay?.setPill(t, s)",
                    [final_label, "pass" if all_passed else "fail"],
                )
                time.sleep(0.9)
                if recorder is not None:
                    recorder.stop()
            context.close()
            browser.close()

        if annotated and out_path is not None and recorder is not None:
            encode_frames(recorder.frames, out_path, tmp_dir)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "ok": all_passed and not page_errors,
        "mode": mode,
        "out": str(out_path) if out_path else None,
        "steps": step_results,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Headless Playwright verifier and annotated recorder")
    parser.add_argument("--plan", required=True, help="Path to JSON plan file, or '-' for stdin")
    parser.add_argument("--out", help="Output .mp4 or .gif path (required for annotated video)")
    parser.add_argument("--mode", choices=["annotated", "raw"], default="annotated")
    args = parser.parse_args()

    raw_plan = sys.stdin.read() if args.plan == "-" else Path(args.plan).read_text()
    plan = json.loads(raw_plan)
    out_path = Path(args.out).resolve() if args.out else None

    result = run_plan(plan, out_path, args.mode)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
