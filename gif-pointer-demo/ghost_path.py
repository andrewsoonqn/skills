"""One continuous cursor stroke per target for recorded UI demos."""
import math
import random

DT_MS = 20
MARGIN = 14


def path(start, finish, spread_override=None, viewport=None, total_ms=None):
    """Return start plus frame endpoints, and the duration of each step."""
    travel = 1000 if total_ms is None else int(total_ms)
    if travel < 1:
        raise ValueError('total_ms must be positive')
    dx, dy = finish[0]-start[0], finish[1]-start[1]
    length = math.hypot(dx, dy)
    bend = random.uniform(-1, 1) * min(length * 0.08, 60) * 0.15
    # A quadratic curve with a bounded control point stays inside the viewport
    # for in-bounds endpoints, without clipping the moving pointer at an edge.
    cx, cy = (start[0]+finish[0])/2, (start[1]+finish[1])/2
    if length:
        cx -= dy/length*bend
        cy += dx/length*bend
    if viewport:
        cx=min(max(MARGIN,cx),viewport[0]-MARGIN)
        cy=min(max(MARGIN,cy),viewport[1]-MARGIN)
    points, times = [start], []
    for elapsed in range(0, travel, DT_MS):
        dt = min(DT_MS, travel-elapsed)
        t = (elapsed+dt)/travel
        # A shallow, single speed peak; never brake and restart mid-move.
        u = t - 0.2 * math.sin(2*math.pi*t)/(2*math.pi)
        v = 1-u
        points.append((v*v*start[0]+2*v*u*cx+u*u*finish[0],
                       v*v*start[1]+2*v*u*cy+u*u*finish[1]))
        times.append(dt)
    points[-1]=finish
    return points,times


def pace_total(points_durations):
    return sum(points_durations[1])
