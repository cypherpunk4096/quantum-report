#!/usr/bin/env python3
"""Render og.png (1200x630 social card) with Pillow. Fonts: DejaVu Sans Mono, DejaVu Sans."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/truetype/dejavu/"
def f(name, size): return ImageFont.truetype(F + name, size)
W, H = 1200, 630
im = Image.new("RGB", (W, H), "#0f131b"); d = ImageDraw.Draw(im)
for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill="#141a25")
for y in range(0, H, 40): d.line([(0, y), (W, y)], fill="#141a25")
d.rectangle([0, 0, 12, H], fill="#a8a0ff")
d.text((64, 52), "CYPHERPUNK2048  ·  CYPHERPUNK4096", font=f("DejaVuSansMono-Bold.ttf", 24), fill="#9aa5ba")
d.text((64, 108), "Quantum compliance", font=f("DejaVuSansMono-Bold.ttf", 68), fill="#e6eaf2")
d.text((64, 190), "architecture", font=f("DejaVuSansMono-Bold.ttf", 68), fill="#e6eaf2")
d.text((64, 292), "Label it by what it runs.", font=f("DejaVuSansMono-Bold.ttf", 38), fill="#a8a0ff")
steps = [("Tier-C", "classical", "#f09aa6", "#3d1a20", 64, 470), ("Tier-A", "crypto-agile", "#f0b961", "#3a2a0c", 440, 430), ("Tier-Q", "post-quantum live", "#5fd6b6", "#11362e", 816, 390)]
for name, sub, fg, bg, x, y in steps:
    d.rounded_rectangle([x, y, x + 320, y + 104], radius=8, fill=bg, outline=fg, width=3)
    d.text((x + 22, y + 16), name, font=f("DejaVuSansMono-Bold.ttf", 34), fill=fg)
    d.text((x + 22, y + 62), sub, font=f("DejaVuSansMono.ttf", 24), fill="#e6eaf2")
for x, y in ((384, 500), (760, 460)):
    d.line([(x + 8, y), (x + 44, y - 24)], fill="#9aa5ba", width=4)
    d.polygon([(x + 50, y - 28), (x + 34, y - 28), (x + 44, y - 14)], fill="#9aa5ba")
d.text((64, 590), "cypherpunk.pythai.net", font=f("DejaVuSansMono-Bold.ttf", 24), fill="#9aa5ba")
d.text((816, 590), "open standards · CC0", font=f("DejaVuSansMono.ttf", 24), fill="#9aa5ba")
out = pathlib.Path(__file__).resolve().parent.parent / "og.png"; im.save(out, optimize=True); print(out, out.stat().st_size)
