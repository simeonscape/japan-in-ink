"""Download the Higgsfield art in art/library.json and prepare it for the ink engine.
Plates -> art/plates/<scene>.jpg at the engine's world size (1404x2496).
Character sheets -> each figure cut out on its own, paper turned transparent, saved as
art/sprites/<sheet>_<row>_<n>.png, plus art/sprites/index.json and a numbered preview
art/sprites/<sheet>_preview.jpg so a person (or Claude) can name each cut-out in art/cast.json."""
import io, json, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'art'); PW, PH = 1404, 2496

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'japan-in-ink-art/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r: return Image.open(io.BytesIO(r.read())).convert('RGB')

def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))

def runs(mask1d, min_gap, min_len):
    out, start, gap = [], None, 0
    for i, v in enumerate(list(mask1d) + [False] * (min_gap + 1)):
        if v:
            if start is None: start = i
            gap = 0; end = i
        elif start is not None:
            gap += 1
            if gap > min_gap:
                if end - start + 1 >= min_len: out.append((start, end + 1))
                start, gap = None, 0
    return out

def cut(im, rows, name, outdir):
    a = np.asarray(im).astype(np.float32)
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(border, axis=0); d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    alpha = np.clip((d - 18) / 30, 0, 1)  # paper -> 0, ink and paint -> 1, soft edge between
    ink = alpha > 0.5
    # fill small holes inside figures (white collars, faces) so they stay opaque
    solid = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    solid = np.asarray(solid) > 127
    H, W = ink.shape; sprites = []
    bands = runs(solid.any(axis=1) if rows == 1 else (solid.sum(axis=1) > 3), min_gap=12, min_len=60)
    if rows == 1: bands = [(0, H)]
    for ri, (y0, y1) in enumerate(bands):
        cols = runs(solid[y0:y1].sum(axis=0) > 2, min_gap=6, min_len=25)
        for ci, (x0, x1) in enumerate(cols):
            sub = solid[y0:y1, x0:x1]; ys = np.where(sub.any(axis=1))[0]
            if len(ys) == 0: continue
            yy0, yy1 = y0 + ys[0], y0 + ys[-1] + 1
            pad = 6; X0, X1, Y0, Y1 = max(0, x0 - pad), min(W, x1 + pad), max(0, yy0 - pad), min(H, yy1 + pad)
            rgba = np.dstack([a[Y0:Y1, X0:X1], np.maximum(alpha[Y0:Y1, X0:X1], solid[Y0:Y1, X0:X1] * 0.0) * 255]).astype(np.uint8)
            # opaque inside the figure's silhouette, soft paper fade outside it
            sil = np.asarray(Image.fromarray((solid[Y0:Y1, X0:X1] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
            rgba[..., 3] = (np.maximum(alpha[Y0:Y1, X0:X1], sil) * 255).astype(np.uint8)
            fn = f'{name}_{ri}_{ci}.png'; Image.fromarray(rgba, 'RGBA').save(os.path.join(outdir, fn))
            sprites.append({'file': fn, 'sheet': name, 'row': ri, 'col': ci, 'w': int(X1 - X0), 'h': int(Y1 - Y0), 'box': [int(X0), int(Y0), int(X1), int(Y1)]})
    # numbered preview
    pv = im.copy(); dr = ImageDraw.Draw(pv)
    for s in sprites:
        dr.rectangle(s['box'], outline=(220, 30, 30), width=2); dr.text((s['box'][0] + 4, s['box'][1] + 4), f"{s['row']}_{s['col']}", fill=(220, 30, 30))
    pv.save(os.path.join(outdir, f'{name}_preview.jpg'), quality=88)
    return sprites

def main():
    lib = json.load(open(os.path.join(ART, 'library.json')))
    os.makedirs(os.path.join(ART, 'plates'), exist_ok=True); os.makedirs(os.path.join(ART, 'sprites'), exist_ok=True)
    for name, url in lib['plates'].items():
        out = os.path.join(ART, 'plates', name + '.jpg')
        if os.path.exists(out) and '--force' not in sys.argv: continue
        cover(get(url), PW, PH).save(out, quality=90); print('plate', name)
    index = []
    for name, sh in lib['sheets'].items():
        im = get(sh['url']); im.save(os.path.join(ART, 'sprites', name + '_sheet.jpg'), quality=92)
        index += cut(im, sh.get('rows', 1), name, os.path.join(ART, 'sprites')); print('sheet', name, len(index))
    json.dump(index, open(os.path.join(ART, 'sprites', 'index.json'), 'w'), indent=1)

if __name__ == '__main__': main()
