"""Human-like mouse path generation for GIF rendering.

Model: sigma-lognormal-style submovements (Plamondon's kinematic theory of
human movement), the same family of models used as the human-vs-bot feature
space in BeCAPTCHA-Mouse (Pattern Recognition 2022). A move is decomposed into
1-3 sequential strokes with locally blended handoffs, each with an asymmetric log-normal-like velocity
profile (peak ~40% into the stroke) and a slightly rotated direction, with the
final stroke acting as a small corrective hook onto the target. This replaces
the earlier single-Bezier approximation: one cubic Bezier has symmetric,
too-smooth kinematics that no real hand produces.

MIT-licensed inspiration: Xetera/ghost-cursor (step counts, overshoot idea).
"""
from __future__ import annotations
import math
import os
import random

MARGIN = 14
DT_MS = 20


def _stroke_points(start, delta, duration_ms, rng, curvature_deg=4.0):
    """One submovement: `delta` displacement over `duration_ms`, gamma-shaped
    velocity peaking ~40% in, direction drifting a few degrees along the way."""
    tp = 0.40 * duration_ms
    k = rng.uniform(2.5, 4.5)
    vx, vy = delta
    base_ang = math.atan2(vy, vx)
    pts, t, x, y = [], 0.0, start[0], start[1]
    total_v = 0.0
    vs = []
    while t < duration_ms:
        r = t / tp
        v = (r ** k) * math.exp(k * (1 - r)) if t > 0 else 0.0
        vs.append(v); total_v += v
        t += DT_MS
    scale = math.hypot(vx, vy) / (total_v * DT_MS)
    ang = base_ang + math.radians(rng.uniform(-curvature_deg, curvature_deg)) * rng.choice((-1, 1))
    for v in vs:
        ang += math.radians(curvature_deg * 2 * rng.uniform(-0.4, 0.4))
        x += math.cos(ang) * v * scale * DT_MS
        y += math.sin(ang) * v * scale * DT_MS
        pts.append((x, y))
    return pts


def _fitts_total_ms(distance):
    """Gemini-calibrated brisk travel: ~0.4-0.8 s for on-canvas moves."""
    t = 260.0 + 240.0 * math.log2(distance / 100.0 + 1.0) / 2.6
    return min(820.0, max(380.0, t))


def path(start, finish, spread_override=None, viewport=None, total_ms=None):
    """Human-like path from start to finish.

    Returns (points, durations_ms): one position and one frame duration per
    step (~20 ms). viewport=(w, h) keeps every point >= MARGIN px inside the
    frame. Travel defaults to 1000 ms. Pair points[1:] with durations.
    """
    rng = random.Random()
    dist = math.hypot(finish[0] - start[0], finish[1] - start[1])
    duration = _fitts_total_ms(dist)

    n_sub = 1 if dist < 170 else (2 if dist < 430 else 3)
    # share out the distance; later strokes smaller (corrective)
    if n_sub == 1:
        shares = [1.0]
    elif n_sub == 2:
        shares = [rng.uniform(0.68, 0.78), 1.0]
    else:
        shares = [rng.uniform(0.5, 0.6), rng.uniform(0.78, 0.86), 1.0]

    pts, cur, joins = [], start, []
    for i, s_share in enumerate(shares):
        target_share = shares[i]
        # endpoint of this stroke: fraction of the way to the target
        frac = s_share if i == len(shares) - 1 else s_share
        end = (start[0] + (finish[0] - start[0]) * frac,
               start[1] + (finish[1] - start[1]) * frac)
        if i == len(shares) - 1:
            end = finish  # last stroke always lands exactly on target
        stroke_dur = duration * (0.5 if i == 0 else 0.32 if i == 1 else 0.22)
        sp = _stroke_points(cur, (end[0] - cur[0], end[1] - cur[1]), stroke_dur, rng)
        pts.extend(sp if i == 0 else sp[1:])
        if i + 1 < n_sub:
            joins.append(len(pts) - 1)
        cur = sp[-1]  # Continue from the rendered endpoint, not the planned waypoint.

    if viewport:
        vw, vh = viewport
        pts = [(min(max(x, MARGIN), vw - MARGIN), min(max(y, MARGIN), vh - MARGIN))
               for x, y in pts]
    # land exactly on the target: taper any residual offset over the final 25%
    off = (finish[0] - pts[-1][0], finish[1] - pts[-1][1])
    if abs(off[0]) > 0.01 or abs(off[1]) > 0.01:
        n = len(pts); tail = max(1, n // 4)
        for i in range(n - tail, n):
            w = (i - (n - tail) + 1) / tail
            pts[i] = (pts[i][0] + off[0] * w, pts[i][1] + off[1] * w)
    # Keep longitudinal progress; attenuate only sideways displacement.
    dx, dy = finish[0] - start[0], finish[1] - start[1]
    def reduce_bend(point):
        if not dist:
            return start
        x, y = point
        t = ((x-start[0])*dx + (y-start[1])*dy) / dist**2
        ax, ay = start[0] + t*dx, start[1] + t*dy
        return (ax + 0.15*(x-ax), ay + 0.15*(y-ay))

    pts = list(map(reduce_bend, pts))
    travel = 1000 if total_ms is None else int(total_ms)
    if travel < 1:
        raise ValueError('total_ms must be positive')
    speed = float(os.environ.get('GIF_CURSOR_SPEED', '1'))
    if not math.isfinite(speed) or speed <= 0:
        raise ValueError('GIF_CURSOR_SPEED must be finite and positive')
    travel = max(1, round(travel / speed))
    # Define the blend in normalized path time, not playback frames. The
    # reference move has 50 intervals; speed changes only the sampling rate.
    joins = [j / (len(pts) - 1) for j in joins]

    def sample(t):
        pos = min(1.0, max(0.0, t)) * (len(pts) - 1)
        i = min(int(pos), len(pts) - 2)
        return tuple(a + (b - a) * (pos - i) for a, b in zip(pts[i], pts[i+1]))

    def blended(t):
        point = sample(t)
        if not joins or t < 3/50 or t > 47/50:
            return point
        gap = min(abs(t - j) for j in joins)
        if gap >= 8/50:
            return point
        weight = (1 + math.cos(math.pi * gap / (8/50))) / 2
        window = [sample(t + k/50) for k in range(-3, 4)]
        return tuple(v + weight * (sum(axis)/7 - v) for v, axis in zip(point, zip(*window)))

    result, durations = [start], []
    elapsed = 0
    while elapsed < travel:
        step = min(DT_MS, travel-elapsed)
        elapsed += step
        result.append(blended(elapsed / travel))
        durations.append(step)
    result[-1] = finish
    return result, durations


def pace_total(points_durations):
    return sum(points_durations[1])
