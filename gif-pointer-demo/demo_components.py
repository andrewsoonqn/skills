"""Shared UI component renderer for GIF pointer demos.

One module, four real component scenes. Import and call `draw(state)` per
frame; the module owns ALL UI pixels. The demo's only job is pointer
choreography on top: travel (ghost_path), hover beats, click rings, and
triggering state changes. Do not restyle or redraw the UI.

Every draw() returns a fresh PIL RGB Image (480x280) with a light background.
"""
from __future__ import annotations
from PIL import Image, ImageDraw, ImageFont
from key_bezel import Bezel

W, H = 480, 280
BG = "#f5f6f8"
CARD = "#ffffff"
BORDER = "#e2e4e9"
TEXT = "#1a1d23"
MUTED = "#7a7f8a"
ACCENT = "#2f6fed"
ACCENT_DARK = "#1e4fc0"
TRACK_OFF = "#cfd3da"
GREEN = "#27a35c"

_font_cache = {}
def _font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        name = "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"
        _font_cache[key] = ImageFont.truetype(name, size)
    return _font_cache[key]

def _canvas():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 64, W, H), 0, fill=CARD, outline=BORDER, width=1)
    d.text((24, 24), "Settings", font=_font(17, True), fill=TEXT)
    return img, d

def _toggle_knob(d, x, y, on, pressed=False):
    track = (GREEN if on else TRACK_OFF)
    d.rounded_rectangle((x, y, x + 52, y + 28), 14, fill=track)
    kx = x + 27 if on else x + 3
    if pressed:
        kx += 1
    d.ellipse((x + (26 if on else 2) + (1 if pressed else 0), y + 2, x + (50 if on else 26) + (1 if pressed else 0), y + 26), fill="#ffffff", outline="#d0d3d9", width=1)

class ToggleScene:
    """Settings row with a notifications toggle. State: {'on':bool,'pressed':bool}"""
    def draw(self, on=False, pressed=False):
        img, d = _canvas()
        d.rounded_rectangle((16, 96, W - 16, 160), 10, fill=CARD, outline=BORDER, width=1)
        d.text((36, 118), "Notifications", font=_font(14), fill=TEXT)
        d.text((36, 136), "Email me about thread activity", font=_font(11), fill=MUTED)
        _toggle_knob(d, W - 84, 114, on, pressed)
        return img

class TooltipScene:
    """Toolbar with an Export icon button. State: {'hover':bool,'pressed':bool}"""
    def draw(self, hover=False, pressed=False):
        img, d = _canvas()
        d.rounded_rectangle((16, 110, 200, 158), 8, fill="#eef1f6")
        x, y, s = 92, 118, 32
        fill = ACCENT_DARK if pressed else (ACCENT if hover else "#3a3f47")
        if pressed:
            y += 1
        d.rounded_rectangle((x, y, x + s, y + s), 7, fill=fill)
        # up-arrow-from-tray icon
        cx, cy = x + s / 2, y + s / 2
        d.line((cx, cy - 8, cx, cy + 4), fill="#ffffff", width=2)
        d.line((cx - 5, cy - 3, cx, cy - 8), fill="#ffffff", width=2)
        d.line((cx + 5, cy - 3, cx, cy - 8), fill="#ffffff", width=2)
        d.line((cx - 8, cy + 8, cx + 8, cy + 8), fill="#ffffff", width=2)
        if hover:
            tip = "Export"
            tw = d.textlength(tip, font=_font(12))
            bx, by = cx - tw / 2 - 10, y - 40
            d.rounded_rectangle((bx, by, bx + tw + 20, by + 26), 6, fill="#1a1d23")
            d.text((bx + 10, by + 5), tip, font=_font(12), fill="#ffffff")
        d.text((240, 126), "Export the current view as an image.", font=_font(12), fill=MUTED)
        return img

class ListScene:
    """Three-item list with drag reordering. State: {'items':[...], 'drag':(index, y)|None}"""
    ITEMS = ["Alpha", "Beta", "Gamma"]
    def draw(self, items=None, drag=None):
        items = items or list(self.ITEMS)
        img, d = _canvas()
        y0 = 104
        order = list(range(len(items)))
        drag_y = drag[1] if drag else None
        # rows compact upward to make room below while dragging (real reorder UX)
        def slot(i):
            y = y0 + i * 56
            if drag is not None and i > drag[0] and drag_y > y0 + drag[0] * 56 + 28:
                y -= 56
            return y
        if drag is not None:
            order.remove(drag[0]); order.append(drag[0])  # lifted item drawn last, on top
        for i in order:
            y = slot(i)
            lifted = drag is not None and drag[0] == i
            top = (max(104, min(drag_y, 240)) if lifted else y)
            if lifted:
                d.rounded_rectangle((24, top + 3, W - 24, top + 49), 8, fill="#dfe3ea")  # shadow
                d.rounded_rectangle((28, top, W - 28, top + 46), 8, fill="#ffffff", outline=ACCENT, width=2)
                d.text((52, top + 14), items[i], font=_font(14, True), fill=TEXT)
            else:
                d.rounded_rectangle((28, y, W - 28, y + 46), 8, fill="#ffffff", outline=BORDER, width=1)
                d.text((52, y + 14), items[i], font=_font(14), fill=TEXT)
            for k in range(3):
                gx = W - 52
                gy = (top + 16 if lifted else y + 16) + k * 6
                d.ellipse((gx, gy, gx + 5, gy + 5), fill="#c3c8d1")
        if drag is not None and drag_y <= y0 + drag[0] * 56 + 28:
            y = y0 + drag[0] * 56  # placeholder only while the vacated slot is still empty
            d.rounded_rectangle((28, y, W - 28, y + 46), 8, outline="#b9c2d4", width=1)
            for x in range(36, W - 40, 14):
                d.line((x, y + 3, x + 7, y + 3), fill="#b9c2d4", width=1)
                d.line((x, y + 43, x + 7, y + 43), fill="#b9c2d4", width=1)
        return img

class ProgressScene:
    """Upload card with progress. State: {'percent':float(0-100),'done':bool,'pressed':bool}"""
    def draw(self, percent=0.0, done=False, pressed=False):
        img, d = _canvas()
        d.rounded_rectangle((16, 96, W - 16, 190), 10, fill=CARD, outline=BORDER, width=1)
        d.text((36, 112), "Uploading report.pdf", font=_font(14, True), fill=TEXT)
        if done:
            d.rounded_rectangle((36, 146, 36 + (W - 72), 146 + 6), 3, fill=GREEN)
            d.rounded_rectangle((36, 146, 216, 172), 6, fill="#e5f6ec")
            d.text((46, 150), "Done - report.pdf uploaded", font=_font(11), fill=GREEN)
        else:
            d.rounded_rectangle((36, 148, W - 36, 162), 7, fill="#e8eaef")
            fillw = max(8, int((W - 72) * percent / 100))
            d.rounded_rectangle((36, 148, 36 + fillw, 162), 7, fill=ACCENT)
            d.text((36, 168), f"Uploading... {int(percent)}%", font=_font(11), fill=MUTED)
        bx, by = W - 140, 112
        d.rounded_rectangle((bx, by + (1 if pressed else 0), bx + 104, by + 30 + (1 if pressed else 0)), 7,
                            fill=ACCENT_DARK if pressed else ACCENT)
        d.text((bx + 26, by + 6 + (1 if pressed else 0)), "Upload", font=_font(12, True), fill="#ffffff")
        return img

SCENES = {
    "toggle": ToggleScene(),
    "tooltip": TooltipScene(),
    "list": ListScene(),
    "progress": ProgressScene(),
}

# ---- SDK pointer layer -----------------------------------------------------

RING = (255, 122, 24)  # orange accent

def draw_pointer(img, x, y):
    """White arrow pointer with dark outline, tip at (x, y)."""
    d = ImageDraw.Draw(img)
    pts = [(x, y), (x + 2, y + 21), (x + 7, y + 16), (x + 12, y + 25),
           (x + 16, y + 22), (x + 11, y + 14), (x + 19, y + 13)]
    d.polygon(pts, fill="#ffffff", outline="#181c22")
    return img

def draw_ring(img, x, y, r):
    ImageDraw.Draw(img).ellipse((x - r, y - r, x + r, y + r), outline=RING, width=3)
    return img

class Recorder:
    """Collects (PIL image, duration ms) frames and saves a verified looping GIF."""
    def __init__(self):
        self.frames, self.durations = [], []
        self.keys = Bezel()
        self.elapsed = 0

    def press(self, keyboard, spec):
        self.keys.press(keyboard, spec, self.elapsed)

    def insert_text(self, keyboard, text):
        self.keys.insert_text(keyboard, text, self.elapsed)

    def add(self, img, ms=25):
        if not self.keys.rows:
            self.frames.append(img)
            self.durations.append(ms)
        else:
            for frame, duration in self.keys.frames(img, self.elapsed, ms):
                self.frames.append(frame)
                self.durations.append(duration)
        self.elapsed += ms
    def hold(self, img, ms):
        while ms > 0:
            step = min(ms, 500); self.add(img, step); ms -= step
    def save(self, out_path):
        self.frames[0].save(out_path, save_all=True, append_images=self.frames[1:],
                            duration=self.durations, loop=0, disposal=2)
        from PIL import Image as I
        g = I.open(out_path)
        # Pillow merges identical consecutive frames and sums their durations
        expected = len(self.frames)
        assert g.info.get("loop") == 0 and 0 < g.n_frames <= expected, "GIF verification failed"
        total_saved = sum(g.info.get("duration", 0) for _ in range(0))
        return out_path
