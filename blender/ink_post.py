# Ink pass: draws brush outlines from Blender's depth/normal/object-id passes, adds watercolour edge pooling and paper.
# Usage: python ink_post.py in.exr out.jpg [frame]
import sys, numpy as np, OpenEXR
from scipy import ndimage as ndi
from PIL import Image

def load(path):
    f = OpenEXR.File(path); ch = {}
    for p in f.parts:
        for k, v in p.channels.items(): ch[k] = v.pixels
    col = ch['ViewLayer.Combined'][..., :3].astype(np.float32)
    z = ch['ViewLayer.Depth.Z'].astype(np.float32)
    n = np.stack([ch[f'ViewLayer.Normal.{a}'] for a in 'XYZ'], -1).astype(np.float32)
    idx = ch['ViewLayer.Object Index.X'].astype(np.float32)
    return col, z, n, idx

def to_srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)

_PAPER = {}
def paper(h, w):
    if (h, w) not in _PAPER:
        r = np.random.default_rng(3)
        fine = ndi.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), 0.7)
        fib = ndi.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (0.6, 4.0))
        blot = ndi.zoom(ndi.gaussian_filter(r.standard_normal((h // 8, w // 8)).astype(np.float32), 6), 8, order=1)[:h, :w]
        blot = np.pad(blot, ((0, h - blot.shape[0]), (0, w - blot.shape[1])), mode='edge')
        p = 1 + 0.018 * fine / fine.std() + 0.012 * fib / fib.std() + 0.014 * blot / (blot.std() + 1e-6)
        yy, xx = np.mgrid[0:h, 0:w]; vig = 1 - 0.10 * (((xx / w - 0.5) * 1.6) ** 2 + ((yy / h - 0.5) * 1.1) ** 2)
        _PAPER[(h, w)] = (p * vig).astype(np.float32)[..., None]
    return _PAPER[(h, w)]

def ink(path, out, frame=0, zscale=1.0, sky=None, mist=0.0, snow=0.0, birds=0, rain=0.0):
    """zscale > 1 for far cameras (town aerials): line weights and crease lines treat depth as z / zscale.
    sky='bokashi': woodblock-print sky, deep blue at the top of the frame fading into the paper ('dawn' adds a rose band
    above the horizon); mist > 0: long horizontal mist bands (kasumi) drifting across the distance; snow > 0: falling snow;
    sky='rain' + rain > 0: a sudden shower as in Hiroshige's Ohashi print, a dark cloud band and fine slanting rain lines."""
    col, z, n, idx = load(path); h, w = z.shape
    col = to_srgb(col)
    z = np.where(z > 1e5, 1e5, z)
    s = w / 1080
    # people and other cut-outs: the index pass averages over samples, so their soft edges read as other objects;
    # grow the mask a few pixels so no dotted ink line is traced round every person
    char = ndi.binary_dilation(idx >= 20000, iterations=max(2, round(3 * s)))
    # edges: object boundaries, depth jumps, creases
    e = np.zeros((h, w), np.float32)
    for dy, dx in ((0, 1), (1, 0)):
        a = slice(0, h - dy), slice(0, w - dx); b = slice(dy, h), slice(dx, w)
        idd = idx[a] != idx[b]
        zz = np.minimum(z[a], z[b]); dz = np.abs(z[a] - z[b]) / np.maximum(zz, 1e-3) > 0.035
        nd = ((n[a] * n[b]).sum(-1) < 0.82) & (np.minimum(z[a], z[b]) < 30 * zscale)
        both_sky = (z[a] >= 1e5) & (z[b] >= 1e5)
        nd = nd & (z[a] < 1e5) & (z[b] < 1e5)
        hit = (idd | dz | nd) & ~(char[a] | char[b]) & ~both_sky
        na = hit & (z[a] <= z[b]); nb = hit & (z[b] < z[a])
        e[a] = np.maximum(e[a], na); e[b] = np.maximum(e[b], nb)
    zn = np.where(z < 1e5, z / zscale, 200)
    # weight: near lines bold, far lines thin and pale (aerial perspective)
    near = np.clip(1 - (zn - 5) / 30, 0, 1); far = np.clip(1 - (zn - 12) / 60, 0.10, 1)
    s = w / 1080
    thick = ndi.grey_dilation(e * near, size=(max(2, round(3 * s)),) * 2)
    line = np.maximum(e * far, thick * 0.95)
    # hand-drawn wobble that boils every 3 frames, and dry-brush breaks
    r = np.random.default_rng(1000 + frame // 3)
    def lowf(sig): v = ndi.gaussian_filter(r.standard_normal((h // 4, w // 4)).astype(np.float32), sig); return ndi.zoom(v / (v.std() + 1e-6), (h / v.shape[0], w / v.shape[1]), order=1)[:h, :w]
    dxm, dym = lowf(6) * 1.1 * s, lowf(6) * 1.1 * s
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    line = ndi.map_coordinates(line, [yy + dym, xx + dxm], order=1, mode='nearest')
    dry = ndi.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (0.8, 2.5))
    line = line * np.clip(0.82 + 0.35 * dry / dry.std(), 0.35, 1.0)
    line = ndi.gaussian_filter(line, 0.55 * s)
    line[char] = 0
    # watercolour pigment pooling along edges inside each wash
    pool = ndi.gaussian_filter(e, 2.2 * s) * (~char)
    col = col * (1 - 0.22 * np.clip(pool * 2.2, 0, 1))[..., None]
    if sky:  # graded sky of the prints: only where the camera sees no geometry at all
        open_ = ndi.gaussian_filter((z >= 1e5).astype(np.float32), 1.2 * s)[..., None]
        t = (yy / h)[..., None]
        blue = np.array([0.20, 0.33, 0.50], np.float32); paperc = np.array([0.93, 0.90, 0.83], np.float32)
        k = np.clip(1 - t / 0.30, 0, 1) ** 1.6
        g = paperc * (1 - k) + blue * k
        if sky == 'rain':  # the dark cloud of a sudden summer shower, heavy at the top of the frame
            kr = np.clip(1 - t / 0.42, 0, 1) ** 1.3; g = paperc * 0.92 * (1 - kr) + np.array([0.17, 0.18, 0.21], np.float32) * kr
        if sky == 'snow':  # heavy grey snow sky
            g = paperc * (1 - k) + np.array([0.42, 0.44, 0.48], np.float32) * k
        if sky == 'night':  # deep indigo dusk with a pale full moon
            g = np.array([0.30, 0.33, 0.45], np.float32) * (1 - k) + np.array([0.08, 0.10, 0.20], np.float32) * k
            mo = (((xx - w * 0.72) ** 2 + (yy - h * 0.16) ** 2) < (0.055 * w) ** 2).astype(np.float32); mo = ndi.gaussian_filter(mo, 1.2 * s)[..., None]
            g = g * (1 - mo) + np.array([0.95, 0.92, 0.80], np.float32) * mo
        if sky == 'dawn':  # a rose band low in the sky, under the blue
            rows = np.where((z >= 1e5).any(1))[0]; hor = (rows.max() / h if len(rows) else 0.5)
            rb = np.exp(-((t - (hor - 0.06)) / 0.05) ** 2) * 0.55; g = g * (1 - rb) + np.array([0.90, 0.62, 0.55], np.float32) * rb
        col = col * (1 - open_) + g * open_
    if birds and sky:  # a skein of geese crossing the open sky, drawn as small brush ticks, drifting frame by frame
        from PIL import ImageDraw
        bm = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(bm); rb = np.random.default_rng(5)
        for f in range(birds):
            cx, cy = w * rb.uniform(0.15, 0.75) + frame * 0.9 * s, h * rb.uniform(0.07, 0.2); n = int(rb.integers(5, 11)); dirx = 1 if rb.random() < 0.5 else -1
            for j in range(n):
                arm = (j + 1) // 2 * (1 if j % 2 else -1)
                bx = cx - dirx * abs(arm) * 16 * s + rb.uniform(-2, 2) * s; by = cy + arm * 9 * s + rb.uniform(-2, 2) * s
                flap = 2.6 * s * np.sin(frame * 0.5 + j)
                L = rb.uniform(5, 7) * s
                dr.line([(bx - L, by - 1.5 * s - flap), (bx, by + 1.2 * s), (bx + L, by - 1.5 * s - flap)], fill=255, width=max(1, round(1.6 * s)))
        bmask = ndi.gaussian_filter(np.asarray(bm, np.float32) / 255, 0.5 * s) * (z >= 1e5)
        line = np.maximum(line, bmask * 0.8)
    if mist > 0:  # kasumi: soft horizontal bands of bare paper over the far distance
        band = 0.5 + 0.5 * np.sin(yy / h * 6.283 * 3.2 + 1.3 + 0.6 * np.sin(xx / w * 2.1))
        band = np.clip((band - 0.55) / 0.3, 0, 1) * np.clip((zn - 120 / zscale) / (500 / zscale), 0, 1) * (z < 1e5)
        mc = np.array([0.24, 0.26, 0.37] if sky == 'night' else [0.93, 0.90, 0.84], np.float32)  # dusk mist is blue, not paper
        col = col * (1 - mist * band[..., None]) + mc * (mist * band[..., None])
    # paper grain over everything (washes sink into the paper)
    col = col * paper(h, w)
    inkc = np.array([0.10, 0.09, 0.085], np.float32)
    a = np.clip(line, 0, 1)[..., None] * 0.92
    col = col * (1 - a) + inkc * a
    if rain > 0:  # rain: two layers of fine straight slanting lines, the near layer darker and longer, falling frame by frame
        from PIL import ImageDraw
        col = col * 0.94
        rl = np.zeros((h, w), np.float32)
        for seed, cnt, (l0, l1), wd, al, sp in ((11, 1250, (50, 130), 1.0, 0.30, 38), (12, 360, (120, 260), 1.6, 0.48, 70)):
            rr = np.random.default_rng(seed); m = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(m); ang = np.radians(9)
            for _ in range(int(cnt * rain)):
                L = rr.uniform(l0, l1) * s; x0 = rr.uniform(-0.1, 1.1) * w; y0 = (rr.uniform(0, 1) * (h + L) + frame * sp * s) % (h + L) - L
                dr.line([(x0, y0), (x0 - L * np.sin(ang), y0 + L * np.cos(ang))], fill=int(255 * al), width=max(1, round(wd * s)))
            rl = np.maximum(rl, np.asarray(m, np.float32) / 255)
        col = col * (1 - rl[..., None]) + np.array([0.20, 0.21, 0.24], np.float32) * rl[..., None]
    if snow > 0:  # falling snow: soft white flakes of a few sizes, nearer ones bigger
        r2 = np.random.default_rng(77); fl = np.zeros((h, w), np.float32)   # same flakes every frame, falling (near ones faster) and drifting
        for size, cnt, sp in ((0.8, 2600, 2.2), (1.4, 900, 3.6), (2.4, 220, 6.0)):
            n_ = int(cnt * snow); y0, x0, ph = r2.random(n_) * h, r2.random(n_) * w, r2.random(n_) * 6.283
            ys = ((y0 + frame * sp * s) % h).astype(int); xs = ((x0 + np.sin(ph + frame * 0.12) * 3 * size * s) % w).astype(int)
            m = np.zeros((h, w), np.float32); m[ys, xs] = 1
            fl = np.maximum(fl, np.clip(ndi.gaussian_filter(m, size * s) * (size * s) ** 2 * 7, 0, 1))
        col = col * (1 - fl[..., None]) + np.array([0.98, 0.98, 0.97], np.float32) * fl[..., None]
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(out, quality=92)

if __name__ == '__main__':
    ink(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
