"""UI SDK demo: one looping GIF showing all four components with human-like
pointer choreography (sigma-lognormal submovements, Gemini-calibrated pacing).

Run: python3 demo.py
"""
import sys, math, random
sys.path.insert(0, "/Users/andrewsoon/.agents/skills/gif-pointer-demo")
from ghost_path import path
from demo_components import SCENES, Recorder, draw_pointer, draw_ring

VP = (480, 280)
HOLD_MS = 900

def move(rec, scene, to_xy, from_xy, state_fn, press_at=None):
    """Ghost travel to to_xy; state_fn(t01) yields scene kwargs per step."""
    pts, durs = path(from_xy, to_xy, viewport=VP)
    n = len(pts)
    for i, ((x, y), ms) in enumerate(zip(pts[1:], durs)):
        img = scene.draw(**state_fn(i / (n - 1)))
        draw_pointer(img, x, y)
        rec.add(img, ms)
    return to_xy

def dwell(rec, scene, at, state_fn, ms=180):
    img = scene.draw(**state_fn(1.0)); draw_pointer(img, *at)
    rec.add(img, ms)

def ring(rec, scene, at, pressed_state, base_state):
    for r in (8, 15, 22):
        img = scene.draw(**pressed_state); draw_ring(img, at[0], at[1], r); draw_pointer(img, *at)
        rec.add(img, 65)
    img = scene.draw(**base_state); draw_pointer(img, *at)
    rec.add(img, 220)

def hold2(rec, scene, at, state, ms):
    img = scene.draw(**state); draw_pointer(img, *at)
    t = 0
    while t < ms:
        step = min(450, ms - t); rec.add(img, step); t += step

def demo():
    rec = Recorder()
    random.seed(11)

    # 1. Toggle: click on, hold, click off
    tg = SCENES["toggle"]
    tgt = (W := 480) - 58, 128
    pos = move(rec, tg, tgt, (60, 240), lambda t: {"on": False})
    ring(rec, tg, tgt, {"on": True, "pressed": True}, {"on": True})
    hold2(rec, tg, tgt, {"on": True}, HOLD_MS)
    ring(rec, tg, tgt, {"on": False, "pressed": True}, {"on": False})
    hold2(rec, tg, tgt, {"on": False}, HOLD_MS)

    # 2. Tooltip: travel, hover beat, click
    tp = SCENES["tooltip"]
    tgt = (108, 134)
    pos = move(rec, tp, tgt, (tgt[0] - 130, 236), lambda t: {"hover": t > 0.75})
    hold2(rec, tp, tgt, {"hover": True}, 700)
    ring(rec, tp, tgt, {"hover": True, "pressed": True}, {"hover": True})
    pos = move(rec, tp, (tgt[0] + 120, 236), tgt, lambda t: {"hover": False})
    hold2(rec, tp, pos, {"hover": False}, 400)

    # 3. List: press Beta, drag below Gamma, release
    ls = SCENES["list"]
    beta = (240, 188)
    pos = move(rec, ls, beta, (80, 250), lambda t: {})
    ring(rec, ls, (beta[0] - 60, beta[1]), {}, {})
    # drag: slower, deliberate path with the card following the pointer
    dpts, ddurs = path((beta[0] - 60, beta[1]), (240, 228), viewport=VP, total_ms=620)
    for (x, y), ms in zip(dpts[1:], ddurs):
        img = ls.draw(drag=(1, y)); draw_pointer(img, x, y); rec.add(img, ms)
    hold2(rec, ls, (240, 228), {"items": ["Alpha", "Gamma", "Beta"]}, HOLD_MS)

    # 4. Progress: click Upload, fill, done
    pr = SCENES["progress"]
    tgt = (392, 127)
    pos = move(rec, pr, tgt, (240, 240), lambda t: {})
    ring(rec, pr, tgt, {"percent": 0, "pressed": True}, {"percent": 0})
    n = 24
    for i in range(1, n + 1):
        img = pr.draw(percent=100 * i / n); draw_pointer(img, *tgt); rec.add(img, 40)
    hold2(rec, pr, tgt, {"done": True}, HOLD_MS)

    out = rec.save("/tmp/sdk-demo/out.gif")
    print("saved", out, len(rec.frames), "frames,", sum(rec.durations), "ms")

if __name__ == "__main__":
    demo()
