"""Cut the named characters out of the Higgsfield sheets in art/sprites/<sheet>_sheet.jpg.

art/library.json "cuts" gives, per sheet, rows of figures: the row's y range, the x ranges where a cut
between two neighbours may run, and the names. Between neighbours the cut is a seam: the path from top
to bottom through the least ink, so touching sleeves are split along their outlines instead of a
straight line. Inside each cut only the figure's own ink is kept, holes inside it (faces, collars) are
made opaque, and the paper around it becomes transparent.
Writes art/sprites/<name>.png, art/sprites/index.json and art/sprites/<sheet>_preview.jpg."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'art', 'sprites')


def seam(cost, lo, hi):
    """Least-cost top-to-bottom path through columns lo..hi (moves at most 1 px a row)."""
    c = cost[:, lo:hi].astype(np.float64) + 0.05
    acc = c.copy(); back = np.zeros(c.shape, np.int8)
    for y in range(1, c.shape[0]):
        prev = acc[y - 1]
        opts = np.stack([np.r_[np.inf, prev[:-1]], prev, np.r_[prev[1:], np.inf]])
        k = np.argmin(opts, axis=0); acc[y] += opts[k, np.arange(len(prev))]; back[y] = k - 1
    x = int(np.argmin(acc[-1])); path = np.zeros(c.shape[0], np.int32)
    for y in range(c.shape[0] - 1, -1, -1):
        path[y] = x + lo; x = int(np.clip(x + back[y, x], 0, c.shape[1] - 1))
    return path


def components(mask):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    return lab, [int(v) for v in ndimage.sum(mask, lab, range(1, n + 1))]


def cut_sheet(name, spec):
    im = Image.open(os.path.join(SPR, name + '_sheet.jpg')).convert('RGB')
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]
    border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    bgc = np.median(border, axis=0); d = np.sqrt(((a - bgc) ** 2).sum(axis=2))
    paper_alpha = np.clip((d - 16) / 28, 0, 1)
    ink = d > 30
    out = []; pv = im.copy(); dr = ImageDraw.Draw(pv)
    for row in spec['rows']:
        y0, y1 = row['y']; band = ink[y0:y1]
        # who owns each pixel: outside the overlap ranges it's simple; inside one, a pixel goes to the
        # neighbour whose robe colours it matches (colour histograms of each figure's own core), and
        # black outlines and unclear pixels go to the nearer side; the map is then smoothed
        rng = row['seams']; nfig = len(row['names']); owner = np.zeros((y1 - y0, W), np.int16)
        edges = [0] + [x for r in rng for x in r] + [W]
        cores = [(edges[2 * i] if i == 0 else rng[i - 1][1], rng[i][0] if i < len(rng) else W) for i in range(nfig)]
        q = (a[y0:y1] // 32).astype(np.int32); code = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
        hists = []
        for c0, c1 in cores:
            cc = code[:, c0:c1][band[:, c0:c1]]; h = np.bincount(cc, minlength=512).astype(np.float64) + 0.5; hists.append(h / h.sum())
        for i in range(nfig):
            c0, c1 = cores[i]; owner[:, c0:c1] = i
        dark = a[y0:y1].max(axis=2) < 70
        for i, (lo, hi) in enumerate(rng):
            zc = code[:, lo:hi]; pl, pr = hists[i][zc], hists[i + 1][zc]
            xs = np.arange(lo, hi)[None, :].repeat(y1 - y0, 0); mid = (lo + hi) / 2
            near_right = xs >= mid
            ratio = np.log(pr / pl)
            right = np.where(np.abs(ratio) > 0.7, ratio > 0, near_right)
            right = np.where(dark[:, lo:hi] | ~band[:, lo:hi], near_right, right)
            right = ndimage.median_filter(right.astype(np.uint8), size=9) > 0
            owner[:, lo:hi] = np.where(right, i + 1, i)
        for i, nm in enumerate(row['names']):
            region = owner == i
            m = band & region
            # neighbours' thin outlines left in an overlap strip: a horizontal opening removes lines under 7 px wide
            zone = np.zeros(W, bool)
            for lo, hi in rng: zone[lo:hi] = True
            opened = ndimage.binary_opening(m, structure=np.ones((1, 7)))
            m = np.where(zone[None, :], opened, m)
            # close small gaps so a figure's strokes join, then keep the big pieces only (drops neighbours' sleeve tips)
            mc = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 127
            mc &= region
            lab, sizes = components(mc)
            if not sizes: continue
            big = max(sizes); keep_ids = [k + 1 for k, s in enumerate(sizes) if s >= max(150, big * 0.1)]
            keep = np.isin(lab, keep_ids)
            ys, xs_ = np.where(keep); bx0, bx1, by0, by1 = xs_.min(), xs_.max() + 1, ys.min(), ys.max() + 1
            pad = 16; bx0, by0 = max(0, bx0 - pad), max(0, by0 - pad); bx1, by1 = min(W, bx1 + pad), min(y1 - y0, by1 + pad)
            k = keep[by0:by1, bx0:bx1]
            # fill holes: whatever paper the outside can't reach is inside the figure
            inside = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(k, 8), structure=np.ones((11, 11))))[8:-8, 8:-8] | k
            solid = np.asarray(Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))) / 255.0
            near = ndimage.binary_dilation(k, iterations=10)
            Y0 = y0 + by0; pa = paper_alpha[Y0:y0 + by1, bx0:bx1] * near
            core = ndimage.binary_erosion(inside, iterations=3)
            solid = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))) / 255.0
            alpha = np.maximum(solid, pa)
            # edge pixels are ink mixed with paper: take the paper out so no light halo shows on dark plates
            rgb = a[Y0:y0 + by1, bx0:bx1].copy(); edge = (~core) & (pa > 0.02)
            ae = np.maximum(pa, 0.05)[..., None]; clean = np.clip((rgb - (1 - ae) * bgc) / ae, 0, 255)
            rgb = np.where(edge[..., None], clean, rgb); alpha = np.where(edge, pa, alpha)
            rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
            fn = nm + '.png'; Image.fromarray(rgba, 'RGBA').save(os.path.join(SPR, fn), optimize=True)
            # feet = lowest row with real ink across at least a few pixels
            out.append({'name': nm, 'file': fn, 'sheet': name, 'w': int(bx1 - bx0), 'h': int(by1 - by0), 'box': [int(bx0), int(Y0), int(bx1), int(y0 + by1)]})
            dr.rectangle(out[-1]['box'], outline=(220, 30, 30), width=2); dr.text((bx0 + 4, Y0 + 4), nm, fill=(220, 30, 30))
    pv.save(os.path.join(SPR, name + '_preview.jpg'), quality=88)
    return out


def main():
    lib = json.load(open(os.path.join(ROOT, 'art', 'library.json')))
    for f in os.listdir(SPR):  # old numbered cut-outs
        if f.endswith('.png'): os.remove(os.path.join(SPR, f))
    index = []
    for name, spec in lib.get('cuts', {}).items():
        index += cut_sheet(name, spec); print('cut', name, len(index))
    json.dump(index, open(os.path.join(SPR, 'index.json'), 'w'), indent=1)


if __name__ == '__main__': main()
