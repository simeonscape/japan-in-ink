"""Finish for the v2 test look: sun and shadow washes, brush lines of varying weight, clean colour, painted sky. Reads the EXR of look.py."""
import sys, numpy as np, OpenEXR
from scipy import ndimage as ndi
from PIL import Image
f32 = np.float32
def load(p):
    ch = {}
    for part in OpenEXR.File(p).parts:
        for k, v in part.channels.items(): ch[k.replace('ViewLayer.', '')] = v.pixels
    rgb = lambda n: np.asarray(ch[n], f32)[..., :3] if n in ch else np.stack([ch[f'{n}.{c}'] for c in 'RGB'], -1).astype(f32)
    nrm = np.stack([ch[f'Normal.{a}'] for a in 'XYZ'], -1).astype(f32)
    idx = ch['Object Index.X'] if 'Object Index.X' in ch else ch['IndexOB.X']
    g = lambda *ns: next(rgb(n) for n in ns if n in ch or f'{n}.R' in ch)
    return g('Emission', 'Emit'), g('Environment', 'Env'), g('Diffuse Direct', 'DiffDir'), g('Diffuse Color', 'DiffCol'), g('Ambient Occlusion', 'AO'), ch['Depth.Z'].astype(f32), nrm, idx.astype(f32)
srgb = lambda x: np.where(np.clip(x, 0, 1) <= 0.0031308, np.clip(x, 0, 1) * 12.92, 1.055 * np.power(np.clip(x, 1e-6, 1), 1 / 2.4) - 0.055)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_C = {}
def noise(h, w, sy, sx, seed):
    k = (h, w, sy, sx, seed)
    if k not in _C:
        q = max(1, int(min(sy, sx) / 2)); r = np.random.default_rng(seed); a = ndi.gaussian_filter(r.standard_normal((h // q + 2, w // q + 2)).astype(f32), (sy / q, sx / q)); a /= a.std() + 1e-6
        _C[k] = (ndi.zoom(a, q, order=1) if q > 1 else a)[:h, :w].astype(f32)
    return _C[k]
def sky(h, w, s):
    """Print sky: clear blue wiped down into warm paper, with long watercolour clouds left white."""
    t = np.linspace(0, 1, h, dtype=f32)[:, None, None]; stops = [(0, (0.19, 0.36, 0.56)), (0.09, (0.36, 0.54, 0.69)), (0.22, (0.68, 0.79, 0.82)), (0.34, (0.92, 0.90, 0.83)), (0.46, (0.985, 0.90, 0.78)), (1, (0.98, 0.90, 0.78))]
    base = np.stack([np.interp(t[:, 0, 0], [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)[:, None, :].repeat(w, 1).astype(f32)
    n = noise(h, w, 16 * s, 120 * s, 41) * 0.9 + noise(h, w, 7 * s, 42 * s, 42) * 0.5 + noise(h, w, 3 * s, 14 * s, 43) * 0.22
    env = np.interp(t[:, 0, 0], [0, 0.05, 0.17, 0.30, 0.42], [-1.6, -0.9, -0.05, 0.05, -0.5])[:, None]
    c = ss(n + env, 0.30, 1.35)[..., None]; under = ss(np.roll(n, -int(9 * s), 0) + env, 0.5, 1.3)[..., None]
    cloud = np.array([1.0, 0.985, 0.95], f32) * (1 - under * 0.0) - (1 - under) * np.array([0.06, 0.045, 0.02], f32)
    return base * (1 - c * 0.80) + cloud * c * 0.80
def paint(path, out, frame=0):
    emit, env, dd, dc, ao, z, n, idx = load(path); h, w = z.shape; s = w / 1080; z = np.minimum(z, 1e5); far = z >= 9e4
    col = srgb(emit); cov = np.clip(dc.mean(-1), 0, 1); L = dd.mean(-1); card = ndi.binary_dilation(idx >= 20000, iterations=1)
    # --- light: two flat washes (sun, shade) with a slightly wet, wandering edge, plus soft contact shade in the corners
    lit = ndi.gaussian_filter(ss(L, 0.03, 0.42), 0.6 * s); wob = noise(h, w, 5 * s, 5 * s, 7)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32); raw = lit; lit = ndi.map_coordinates(lit, [yy + wob * 1.0 * s, xx + noise(h, w, 5 * s, 5 * s, 8) * 1.0 * s], order=1, mode='nearest'); near_card = ndi.binary_dilation(card, iterations=max(2, round(4 * s))); lit = np.where(near_card, raw, lit)
    a = ndi.gaussian_filter(np.clip(ao.mean(-1), 0, 1), 1.6 * s); a = np.where(far, 1, a); fade = np.clip(1 - (z - 40) / 420, 0.35, 1)
    hero = idx > 31990   # the shot's character is lit evenly (the average of the light where they stand), so shadows never cut up a face
    for core in (hero, (idx >= 20000) & ~hero):   # half-covered pixels along a cut-out's edge take the light of the ground behind it: no bright fringe
        if core.any(): fat = ndi.binary_dilation(core, iterations=2); j = ndi.distance_transform_edt(fat, return_distances=False, return_indices=True); lit = np.where(fat & ~core, lit[j[0], j[1]], lit)
    if hero.any(): lit = np.where(hero, 1 - 0.55 * (1 - raw[hero].mean()), lit)
    shade = (1 - lit) * cov * fade * (0.94 + 0.06 * noise(h, w, 22 * s, 30 * s, 9)); pool = np.clip(ndi.gaussian_filter(shade, 3 * s) - ndi.gaussian_filter(shade, 9 * s), 0, 1)
    tint = np.array([0.56, 0.60, 0.78], f32); sun = np.array([1.045, 1.025, 0.985], f32)
    m = sun * (1 - shade[..., None]) + tint * shade[..., None]; m = m * (1 - 0.30 * pool[..., None]); col = np.where(far[..., None], col, col * m)
    occ = (1 - a) * (~card) * np.clip(1 - z / 160, 0.2, 1); col = col * (1 - np.clip(occ * 0.62, 0, 0.6)[..., None] * np.array([0.80, 0.84, 0.70], f32))
    # --- distance: things sink into warm morning haze
    hz = ss(z, 45, 900)[..., None] * 0.52 * (~far)[..., None] * (z < 2000)[..., None]; col = col * (1 - hz) + np.array([0.955, 0.905, 0.82], f32) * hz
    # --- brush lines: outlines bold and dark close by, inner edges fine, all of it pale far away
    card = ndi.binary_dilation(idx >= 20000, iterations=max(2, round(3 * s)))   # no computed line round a drawn cut-out: it has its own
    eo, ei = np.zeros((h, w), f32), np.zeros((h, w), f32)
    for dy, dx in ((0, 1), (1, 0)):
        A, B = (slice(0, h - dy), slice(0, w - dx)), (slice(dy, h), slice(dx, w)); zm = np.minimum(z[A], z[B]); jump = np.abs(z[A] - z[B]) / np.maximum(zm, 1e-3); ok = ~(card[A] | card[B]) & (zm < 9e4)
        o = (jump > 0.05) & ok; i = (((idx[A] != idx[B]) & (jump > 0.0012)) | ((n[A] * n[B]).sum(-1) < 0.80)) & (zm < 60) & ok & ~o; near = z[A] <= z[B]
        for e, q in ((eo, o), (ei, i)): e[A] = np.maximum(e[A], q & near); e[B] = np.maximum(e[B], q & ~near)
    wt = np.clip(1 - (z - 6) / 34, 0, 1); dens = np.clip(1.05 - z / 75, 0.16, 1); k = max(2, round(2.6 * s))
    # crowded tiles and lattices far away would turn into a black net: thin the lines where they pack together
    pack = ndi.uniform_filter(np.maximum(eo, ei), int(15 * s) | 1); thin = np.clip(1.25 - pack * 2.0, 0.22, 1)
    line = np.maximum(ndi.grey_dilation(eo * wt, size=(k, k)), eo * dens * thin) ; line = np.maximum(line, ei * 0.62 * dens * thin)
    press = np.clip(0.80 + 0.22 * noise(h, w, 26 * s, 26 * s, 60 + (frame // 4) % 4), 0.35, 1.1)
    line = ndi.map_coordinates(line, [yy + noise(h, w, 11 * s, 11 * s, 70 + (frame // 4) % 4) * 0.8 * s, xx + noise(h, w, 11 * s, 11 * s, 80 + (frame // 4) % 4) * 0.8 * s], order=1, mode='nearest'); line = ndi.gaussian_filter(line * press, 0.5 * s); line[card] = 0
    wet = ndi.gaussian_filter(eo, 3 * s) * ~card; col = col * (1 - 0.16 * np.clip(wet * 2, 0, 1))[..., None]
    # --- sky, paper, colour
    op = ndi.gaussian_filter(far.astype(f32), 0.7 * s)[..., None]; col = col * (1 - op) + sky(h, w, s) * op
    ink = np.array([0.115, 0.085, 0.09], f32); a_ = np.clip(line, 0, 1)[..., None] * 0.94; col = col * (1 - a_) + ink * a_
    lum = col.mean(-1, keepdims=True); col = lum + (col - lum) * 1.0; col = np.clip(col, 0, 1); col = col + (col * col * (3 - 2 * col) - col) * 0.22
    if hero.any():   # the renderer leaves the character's outline speckled: even it out in a two pixel band
        band = ndi.gaussian_filter((ndi.binary_dilation(hero, iterations=2) & ~ndi.binary_erosion(hero, iterations=2)).astype(f32), 0.6)[..., None]
        soft = np.stack([ndi.gaussian_filter(ndi.percentile_filter(col[..., i], 38, size=3), 0.55) for i in range(3)], -1); col = col * (1 - band) + soft * band
    grain = 1 + 0.012 * noise(h, w, 0.8, 0.8, 3) + 0.010 * noise(h, w, 30 * s, 30 * s, 4); col = col * grain[..., None]
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(out, quality=94, subsampling=0)
if __name__ == '__main__': paint(sys.argv[1], sys.argv[2], 36)
