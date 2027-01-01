"""Contact sheet of a preview render (film.py --preview: first, middle and last frame of every shot), to check framing
before the full render.   python blender/film/preview_sheet.py <film dir> <film spec> out.jpg [--cols 8]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
d, spec, out = sys.argv[1:4]; cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 8
S = {str(s['id']): s for s in json.load(open(spec))['shots']}
ids = sorted((k for k in os.listdir(d) if os.path.isdir(os.path.join(d, k))), key=int)
W, H = 240, 427; rows = (len(ids) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * (H + 34)), 'white'); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('DejaVuSans.ttf', 13)
except OSError: font = ImageFont.load_default()
for n, k in enumerate(ids):
    fr = sorted(f for f in os.listdir(os.path.join(d, k)) if f.endswith('.jpg')); f = fr[len(fr) // 2]
    im = Image.open(os.path.join(d, k, f)).convert('RGB'); im.thumbnail((W, H)); x, y = (n % cols) * W, (n // cols) * (H + 34)
    sheet.paste(im, (x, y)); s = S.get(k, {})
    dr.text((x + 4, y + H + 2), f"{k}  {s.get('group', '')}", fill='black', font=font)
    dr.text((x + 4, y + H + 17), f"{s.get('start', 0):.1f}-{s.get('end', 0):.1f} s  lens {s.get('lens', '')}", fill=(90, 90, 90), font=font)
sheet.save(out, quality=85); print('wrote', out, len(ids), 'shots')
# a stickman film is previewed with every 8th frame: each take as a strip, left to right, six rows a page (preview_takes_1.jpg, ...)
w, h, per = 200, 356, 10; rows = []
for k in ids:
    fr = sorted(f for f in os.listdir(os.path.join(d, k)) if f.endswith('.jpg'))
    if len(fr) > 3: rows += [(k, fr[i:i + per]) for i in range(0, len(fr), per)]
for p in range(0, len(rows), 6):
    pg = Image.new('RGB', (w * per, (h + 20) * len(rows[p:p + 6])), 'white'); dr = ImageDraw.Draw(pg)
    for r, (k, fr) in enumerate(rows[p:p + 6]):
        for i, f in enumerate(fr):
            pg.paste(Image.open(os.path.join(d, k, f)).convert('RGB').resize((w, h)), (i * w, r * (h + 20) + 18)); dr.text((i * w + 4, r * (h + 20) + 2), f"take {k}  {(int(f[:-4]) - 1) / 24:.1f} s", fill='black', font=font)
    pg.save(out.replace('_sheet.jpg', f'_takes_{p // 6 + 1}.jpg'), quality=86)
