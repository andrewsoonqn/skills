"""Scripted-input subset of KeyCastr's default visualizer. See licenses/KeyCastr.md.
Reference: github.com/keycastr/keycastr, KCDefaultVisualizer and KCKeystrokeConversionTests.
No global listener, keyboard-layout inference, or wall-clock timers.
"""

from PIL import Image, ImageDraw, ImageFont

MODS = {"Control": "⌃", "Alt": "⌥", "Shift": "⇧", "Meta": "⌘"}
KEYS = {
    "Tab": "⇥",
    "Enter": "↩",
    "Escape": "⎋",
    "ArrowUp": "⇡",
    "ArrowDown": "⇣",
    "ArrowLeft": "⇠",
    "ArrowRight": "⇢",
    "Backspace": "⌫",
    "Delete": "⌦",
    "Space": "␣",
    " ": "␣",
}


def label(spec):
    # Consume only known modifier prefixes (the plus key itself is valid).
    mods = set()
    while "+" in spec and spec.partition("+")[0] in MODS:
        mod, _, spec = spec.partition("+")
        mods.add(mod)
    if spec == "Tab" and "Shift" in mods:
        mods.remove("Shift")
        name = "⇤"
    else:
        name = KEYS.get(spec, spec)
        if mods and len(spec) == 1 and len(spec.upper()) == 1:
            name = spec.upper()
    return "".join(v for k, v in MODS.items() if k in mods) + name


class Bezel:
    def __init__(self):
        self.rows = []
        self.group = False
        self.font = None

    def add(self, text, ms, group=False):
        self.rows = [(s, t) for s, t in self.rows if ms - t < 2200]
        if group and self.rows and self.group and ms - self.rows[-1][1] < 500:
            text = self.rows.pop()[0] + text
        self.rows.append((text, ms))
        self.group = group

    def press(self, keyboard, spec, ms):
        keyboard.press(spec)
        self.add(label(spec), ms, group=len(spec) == 1)

    def insert_text(self, keyboard, text, ms):
        keyboard.insert_text(text)
        display = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "↩")
        self.add(display, ms, group=True)

    def frames(self, base, start, duration):
        if self.font is None:
            try:
                self.font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)
            except OSError:
                self.font = ImageFont.truetype("DejaVuSansMono.ttf", 22)
        now = start
        end = start + duration
        while now < end:
            overlay = Image.new("RGBA", base.size)
            d = ImageDraw.Draw(overlay)
            x, y = base.width - 20, base.height - 18
            changes = [end]
            for text, t in reversed(self.rows):
                age = now - t
                if not 0 <= age < 2200:
                    continue
                fade = min(1, (2200 - age) / 200)
                changes.append(t + 2000 if age < 2000 else min(now + 20, t + 2200))
                if y < 40:
                    break
                limit = max(1, int((x - 44) / self.font.getlength("M")))
                if len(text) > limit:
                    text = "…" + text[1 - limit :] if limit > 1 else "…"
                width = round(d.textlength(text, font=self.font)) + 32
                d.rounded_rectangle(
                    (x - width, y - 40, x, y),
                    radius=16,
                    fill=(0, 0, 0, round(204 * fade)),
                )
                d.text(
                    (x - width / 2, y - 20),
                    text,
                    font=self.font,
                    anchor="mm",
                    fill=(255, 255, 255, round(255 * fade)),
                )
                y -= 47
            stop = min(changes)
            yield (
                Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB"),
                stop - now,
            )
            now = stop
        self.rows = [(s, t) for s, t in self.rows if end - t < 2200]
