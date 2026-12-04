"""Builds Docs/logo/Logo_A_Monolith.png (1024x1024, transparent): option A from the logo mocks (monolith + rising
bubbles + 'sculpting / senses'). Placeholder until the final logo. Run: python Tools/make_logo.py"""
from PIL import Image, ImageDraw, ImageFont
import os
S, W = 4.0, 1024
OUT = os.path.join(os.path.dirname(__file__), '..', 'Docs', 'logo', 'Logo_A_Monolith.png')
X = lambda x: 512 + (x - 130) * S
Y = lambda y: (y - 20) * S + 8
im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
CONCRETE, EDGE, AMBER, TEXT = (189, 188, 182, 255), (230, 228, 222, 255), (232, 166, 74, 255), (233, 230, 223, 255)
d.rectangle([X(112), Y(62), X(148), Y(180)], fill=CONCRETE, outline=EDGE, width=4)
for cx, cy, r, w in [(160, 74, 8, 2), (172, 55, 5, 1.6), (162, 41, 3.5, 1.4), (177, 32, 2.5, 1.2)]:
    d.ellipse([X(cx - r), Y(cy - r), X(cx + r), Y(cy + r)], outline=AMBER, width=int(w * S))
font = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', 64)
try:
    font.set_variation_by_name('Light')
except Exception:
    pass
def spaced(text, y, col, track=16):
    widths = [d.textlength(c, font=font) for c in text]
    x = 512 - (sum(widths) + track * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=col, anchor='ls')
        x += w + track
spaced('sculpting', Y(214), TEXT)
spaced('senses', Y(236), AMBER)
im.save(OUT)
print('saved', os.path.abspath(OUT))
