"""Texture for a bangasa (oiled-paper umbrella) carrying a shop mark: u = angle round the shaft (u 0.25 = the umbrella's local -y), v = distance from the
apex (0) to the rim (1). The mark is brushed three times round the canopy, upright when the umbrella is seen from the side.

    python blender/film/mark_tex.py 越 out.png [font.ttf]
"""
import sys, math
from PIL import Image, ImageDraw, ImageFont
mark, out = sys.argv[1], sys.argv[2]; font = sys.argv[3] if len(sys.argv) > 3 else '/tmp/fonts/YujiSyuku-Regular.ttf'
W, H = 3072, 768
im = Image.new('L', (W, H), 0)
for k in range(3):
    cell = Image.new('L', (420, 420), 0); d = ImageDraw.Draw(cell)
    d.ellipse((14, 14, 406, 406), outline=255, width=30)
    f = ImageFont.truetype(font, 280); bb = d.textbbox((0, 0), mark, font=f)
    d.text((210 - (bb[0] + bb[2]) / 2, 210 - (bb[1] + bb[3]) / 2), mark, fill=255, font=f)
    # the canopy is wider (round the shaft) than it is deep (apex to rim): squeeze the cell to keep the mark round on it
    cw = 600; cell = cell.resize((cw, int(H * 0.66)))
    im.paste(cell, (int(W * ((k / 3 + 0.25) % 1)) - cw // 2, int(H * 0.30)))
im.save(out)
