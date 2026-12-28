"""The paint pass of the filmed town: reads the EXR passes set up by look.py and paints the finished frame. Two flat washes
for sun and shade with a slightly wet edge, contact shade in the corners, distance haze, brush lines (bold outlines near,
fine inner lines, pale far away), a painted sky for each mood, weather and paper.

    paint(exr, jpg, frame, mood='day'|'rain'|'night'|'snow', zscale=1, mist=0.2, sky=None|'dawn', indoor=False, way=0-7 (which part of the sky))
"""
import sys, numpy as np, OpenEXR
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
f32 = np.float32
P3D = 19100    # 3D people: 19100 + 100 per person + part (part 0 = the head)
SUN = {'day': (-0.595, -0.489, 0.638), 'night': (0.535, -0.450, 0.707), 'rain': (-0.188, -0.282, 0.941), 'snow': (-0.689, -0.556, 0.467)}     # as in look.py
HERO = 31990   # pass index from here up: the shot's own characters
def C(*v): return np.array(v, f32)
def load(p):
    ch = {}
    for part in OpenEXR.File(p).parts:
        for k, v in part.channels.items(): ch[k.replace('ViewLayer.', '')] = v.pixels
    def rgb(*ns):
        for n in ns:
            if n in ch: return np.asarray(ch[n], f32)[..., :3]
            if f'{n}.R' in ch: return np.stack([ch[f'{n}.{c}'] for c in 'RGB'], -1).astype(f32)
        raise KeyError(ns)
    nrm = np.stack([ch[f'Normal.{a}'] for a in 'XYZ'], -1).astype(f32); idx = ch['Object Index.X'] if 'Object Index.X' in ch else ch['IndexOB.X']
    return rgb('Emission', 'Emit'), rgb('Diffuse Direct', 'DiffDir').mean(-1), rgb('Diffuse Color', 'DiffCol').mean(-1), rgb('Ambient Occlusion', 'AO').mean(-1), ch['Depth.Z'].astype(f32), nrm, idx.astype(f32), rgb('Environment', 'Env').mean(-1)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - 0.055).astype(f32)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_N = {}
def noise(h, w, sy, sx, seed):
    k = (h, w, round(sy, 3), round(sx, 3), seed)
    if k not in _N:
        q = max(1, int(min(sy, sx) / 2)); r = np.random.default_rng(seed); a = ndi.gaussian_filter(r.standard_normal((h // q + 2, w // q + 2)).astype(f32), (sy / q, sx / q)); a /= a.std() + 1e-6
        _N[k] = (ndi.zoom(a, q, order=1) if q > 1 else a)[:h, :w].astype(f32)
    return _N[k]
def soft(a, sig):   # wide blurs at quarter size
    if sig < 5: return ndi.gaussian_filter(a, sig)
    h, w = a.shape; b = ndi.gaussian_filter(a[::4, ::4], sig / 4); return ndi.zoom(b, (h / b.shape[0], w / b.shape[1]), order=1)[:h, :w]

# ------------------------------------------------------------------ moods: colours of light, shade, haze, sky and ink
MOOD = {
    'day':   dict(sun=C(1.045, 1.025, 0.985), shade=C(0.56, 0.60, 0.78), haze=C(0.955, 0.905, 0.82), hz=0.52, ink=C(0.115, 0.085, 0.09), curve=0.22),
    'rain':  dict(sun=C(0.90, 0.915, 0.93), shade=C(0.52, 0.57, 0.67), haze=C(0.72, 0.745, 0.76), hz=0.80, ink=C(0.10, 0.09, 0.10), curve=0.16),
    'snow':  dict(sun=C(1.03, 1.02, 1.00), shade=C(0.60, 0.68, 0.86), haze=C(0.83, 0.855, 0.885), hz=0.70, ink=C(0.115, 0.10, 0.12), curve=0.20),
    'night': dict(sun=C(1.10, 1.15, 1.22), shade=C(0.52, 0.55, 0.80), haze=C(0.235, 0.29, 0.45), hz=0.62, ink=C(0.035, 0.035, 0.075), curve=0.10),
    'room':  dict(sun=C(1.06, 1.035, 0.985), shade=C(0.80, 0.755, 0.74), haze=C(0.955, 0.905, 0.82), hz=0.52, ink=C(0.115, 0.085, 0.09), curve=0.20),
}
SKY = {   # colour stops from the top of the frame down
    'day':   [(0, (0.19, 0.36, 0.56)), (0.09, (0.36, 0.54, 0.69)), (0.22, (0.68, 0.79, 0.82)), (0.34, (0.92, 0.90, 0.83)), (0.46, (0.985, 0.90, 0.78))],
    'dawn':  [(0, (0.24, 0.34, 0.54)), (0.10, (0.45, 0.52, 0.68)), (0.22, (0.80, 0.70, 0.74)), (0.33, (0.96, 0.74, 0.62)), (0.46, (0.995, 0.88, 0.70))],
    'rain':  [(0, (0.17, 0.19, 0.24)), (0.12, (0.29, 0.32, 0.37)), (0.28, (0.50, 0.53, 0.56)), (0.46, (0.70, 0.725, 0.735))],
    'snow':  [(0, (0.36, 0.41, 0.49)), (0.12, (0.50, 0.55, 0.62)), (0.28, (0.69, 0.73, 0.78)), (0.46, (0.83, 0.855, 0.885))],
    'night': [(0, (0.045, 0.075, 0.19)), (0.12, (0.075, 0.125, 0.28)), (0.28, (0.135, 0.205, 0.38)), (0.46, (0.245, 0.315, 0.47))],
}
_S = {}
def sky_image(h, w, s, kind, way=0):
    """way 0-7: which part of the sky the shot looks at, so two views never carry the same clouds."""
    if (h, w, kind, way) in _S: return _S[(h, w, kind, way)]
    noise = lambda a, b, c, d, seed: globals()['noise'](a, b, c, d, seed + 100 * way)
    t = np.linspace(0, 1, h, dtype=f32); st = SKY[kind] + [(1, SKY[kind][-1][1])]
    base = np.stack([np.interp(t, [a for a, _ in st], [c[i] for _, c in st]) for i in range(3)], -1)[:, None, :].repeat(w, 1).astype(f32)
    n = noise(h, w, 16 * s, 120 * s, 41) * 0.9 + noise(h, w, 7 * s, 42 * s, 42) * 0.5 + noise(h, w, 3 * s, 14 * s, 43) * 0.22
    if kind in ('day', 'dawn'):
        env = np.interp(t, [0, 0.05, 0.17, 0.30, 0.42], [-1.6, -0.9, -0.05, 0.05, -0.5])[:, None]
        c = ss(n + env, 0.30, 1.35)[..., None]; under = ss(np.roll(n, -int(9 * s), 0) + env, 0.5, 1.3)[..., None]
        top = C(1.0, 0.985, 0.95) if kind == 'day' else C(1.0, 0.90, 0.84); cloud = top - (1 - under) * (C(0.06, 0.045, 0.02) if kind == 'day' else C(0.10, 0.14, 0.10)); out = base * (1 - c * 0.80) + cloud * c * 0.80
    elif kind in ('rain', 'snow'):   # wet-in-wet cloud banks: dark bellies, torn lower edges
        n2 = noise(h, w, 30 * s, 110 * s, 44) + 0.55 * noise(h, w, 11 * s, 46 * s, 45); env = np.interp(t, [0, 0.10, 0.30, 0.45], [0.7, 0.4, -0.4, -1.6])[:, None]
        d = ss(n2 + env, -0.2, 1.7)[..., None]; k = 0.36 if kind == 'rain' else 0.20; out = base * (1 - d * k); hi = ss(n + env * 0.4, 0.9, 1.8)[..., None]; out = out + (1 - out) * hi * 0.13
    else:   # night: a full moon with a halo, thin lit clouds, stars
        yy, xx = np.mgrid[0:h, 0:w].astype(f32); mx, my, mr = w * (0.70, 0.26, 0.58, 0.78, 0.34, 0.66, 0.22, 0.50)[way], h * 0.135, 0.062 * w; d = np.hypot(xx - mx, yy - my)
        env = np.interp(t, [0, 0.10, 0.22, 0.40], [-1.4, -0.3, 0.1, -0.4])[:, None]; c = ss(n + env, 0.5, 1.6)
        r = np.random.default_rng(9 + way); stars = np.zeros((h, w), f32); q = r.random((190, 3)); stars[(q[:, 0] * h * 0.40).astype(int), (q[:, 1] * w).astype(int)] = 0.4 + q[:, 2] * 0.6
        stars = np.clip(ndi.gaussian_filter(stars, 0.85 * s) * (0.85 * s) ** 2 * 9, 0, 1) * (1 - c) * (d > mr * 1.5)
        halo = np.exp(-np.maximum(d - mr, 0) / (0.13 * w)) * 0.42; out = base + (C(0.80, 0.80, 0.72) - base) * halo[..., None]
        out = out + (C(0.44, 0.50, 0.64) - out) * (c * (0.20 + 0.5 * halo))[..., None]; out = out + (C(0.96, 0.95, 0.86) - out) * stars[..., None] * 0.85
        moon = ndi.gaussian_filter((d < mr).astype(f32), 0.9 * s); face = 1 - 0.07 * ss(noise(h, w, 9 * s, 12 * s, 47), 0.1, 1.2); out = out * (1 - moon[..., None]) + C(0.985, 0.955, 0.84) * face[..., None] * moon[..., None]
    _S[(h, w, kind, way)] = out.astype(f32); return _S[(h, w, kind, way)]

def slant(h, w, s, frame, layers, deg):
    """Rain: straight slanting lines in layers (seed, count, (shortest, longest), width, strength, speed), falling frame by frame."""
    out = np.zeros((h, w), f32); an = np.radians(deg)
    for seed, cnt, (l0, l1), wd, al, sp in layers:
        rr = np.random.default_rng(seed); m = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(m)
        for _ in range(cnt):
            L = rr.uniform(l0, l1) * s; x0 = rr.uniform(-0.1, 1.2) * w; y0 = (rr.uniform(0, 1) * (h + L) + frame * sp * s) % (h + L) - L
            dr.line([(x0, y0), (x0 - L * np.sin(an), y0 + L * np.cos(an))], fill=int(255 * al), width=max(1, round(wd * s)))
        out = np.maximum(out, np.asarray(m, f32) / 255)
    return out

def paint(path, out, frame=0, mood='day', zscale=1.0, mist=0.0, sky=None, indoor=False, way=0):
    emit, L, cov, ao, z, n, idx, env = load(path); h, w = z.shape; s = w / 1080; z = np.minimum(z, 1e5); far = z >= 9e4; zn = np.where(far, 1e5, z / zscale)
    P = MOOD['room' if indoor and mood in ('day', 'snow', 'rain') else mood]; col = srgb(emit); cov = np.clip(cov, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32); hero = idx > HERO; cut = idx >= 20000; card1 = ndi.binary_dilation(cut, iterations=1); up = np.clip(n[..., 2], 0, 1)
    # --- light: two flat washes (sun, shade) with a slightly wet, wandering edge, plus soft contact shade in the corners
    if mood == 'rain': raw = 0.50 + 0.50 * up; raw = np.where(cut, 0.86, raw); raw = ndi.gaussian_filter(raw, 0.6 * s)   # an overcast sky lights from above, no shadows
    else: raw = ndi.gaussian_filter(ss(L, 0.03, 0.42), 0.6 * s)
    if mood == 'snow': raw = 0.45 * raw + 0.55 * np.where(cut, 0.9, 0.45 + 0.55 * up)
    if indoor: raw = np.maximum(raw, np.where(cut, 0.9, 0.34 + 0.30 * up + 0.22 * np.clip(-n[..., 1], 0, 1)))
    lit = ndi.map_coordinates(raw, [yy + noise(h, w, 5 * s, 5 * s, 7) * s, xx + noise(h, w, 5 * s, 5 * s, 8) * s], order=1, mode='nearest')
    lit = np.where(ndi.binary_dilation(card1, iterations=max(2, round(4 * s))), raw, lit)
    a = ndi.gaussian_filter(np.clip(ao, 0, 1), 1.6 * s); a = np.where(far, 1, a); fade = np.clip(1 - (zn - 40) / 420, 0.35, 1)
    for core in (hero, cut & ~hero):   # half-covered pixels along a cut-out's edge take the light of what is behind them: no bright fringe
        if core.any(): fat = ndi.binary_dilation(core, iterations=2); j = ndi.distance_transform_edt(fat, return_distances=False, return_indices=True); lit = np.where(fat & ~core, lit[j[0], j[1]], lit)
    if hero.any(): lit = np.where(hero, 1 - 0.55 * (1 - raw[hero].mean()), lit)   # the shot's characters are lit evenly: a shadow never cuts up a face
    hd, cnt = ndi.label((idx >= P3D) & (idx < 20000) & (idx % 100 == 0))     # a 3D person's head: one soft edge of shade that rolls over the face, no shadow blots from nose and brow
    for k in range(1, cnt + 1):
        q = hd == k; t = ss((n[q] * SUN[mood]).sum(-1), -0.12, 0.30); hot = t > 0.6; lit[q] = t * (np.clip(raw[q][hot].mean() * 1.25, 0, 1) if hot.sum() > 12 else 1)
    shade = (1 - lit) * cov * fade * (0.94 + 0.06 * noise(h, w, 22 * s, 30 * s, 9)); pool = np.clip(ndi.gaussian_filter(shade, 3 * s) - soft(shade, 9 * s), 0, 1)
    m = P['sun'] * (1 - shade[..., None]) + P['shade'] * shade[..., None]; m = m * (1 - 0.30 * pool[..., None]); col = np.where(far[..., None], col, col * m)
    occ = (1 - a) * (~card1) * np.clip(1 - zn / 160, 0.2, 1); col = col * (1 - np.clip(occ * 0.62, 0, 0.6)[..., None] * C(0.80, 0.84, 0.70))
    # --- weather on the ground
    if mood == 'rain':   # wet earth: darker, with pale streaks of sky lying in it
        g = ss(up, 0.96, 0.995) * (zn < 90) * (~cut); g = g * (1 - 0.85 * ss(col[..., 1] - np.maximum(col[..., 0], col[..., 2]), 0.01, 0.05))   # grass drinks the rain
        r = ss(noise(h, w, 2.2 * s, 26 * s, 21) + 0.8 * noise(h, w, 7 * s, 80 * s, 22), 0.55, 1.5) * np.clip(1 - zn / 80, 0, 1)
        col = col * (1 - 0.20 * g[..., None]); col = col + (C(0.74, 0.78, 0.81) - col) * (g * r * 0.42)[..., None]
    glow = None
    if mood == 'snow':   # trodden, drifted snow: blue hollows, never plain white paper
        g = ss(up, 0.90, 0.99) * ss(col.min(-1), 0.66, 0.84) * (zn < 120) * (~cut); r = ss(noise(h, w, 9 * s, 60 * s, 23) + 0.8 * noise(h, w, 24 * s, 150 * s, 24), -0.8, 2.2)
        col = col * (1 - (g * (0.05 + 0.11 * r))[..., None] * C(1.0, 0.72, 0.28))
    if mood == 'night':   # lamps, lit paper and fires spill warm light over what is round them
        warm = np.clip((col[..., 0] - col[..., 2]) * 2.2 - 0.42, 0, 1) * ss(col[..., 0], 0.60, 0.90) * (~far)
        glow = 0.75 * soft(warm, 11 * s) + 1.0 * soft(warm, 34 * s) + 1.1 * soft(warm, 95 * s)
    # --- distance: things sink into the haze of the hour, long bands of mist lie across it
    hz = ss(zn, 45, 900) * P['hz'] * ~far * (z < 2000)
    if mood in ('rain', 'snow'): hz = np.maximum(hz, ss(zn, 25, 420) * P['hz'] * ~far)
    haze = P['haze']
    if mood in ('rain', 'snow'):   # far things sink into the sky of the day, so hills are only a paler or darker breath in it
        q = (ss(zn, 90, 420) * (0.86 if mood == 'rain' else 0.80))[..., None]; haze = haze * (1 - q) + (sky_image(h, w, s, mood, way) * 0.93 + 0.03) * q
    if mood == 'day': q = (0.85 * ss(zn, 220, 1000))[..., None]; haze = haze * (1 - q) + C(0.66, 0.775, 0.81) * q   # far hills turn blue against the pale horizon
    if mist > 0: band = 0.5 + 0.5 * np.sin(yy / h * 6.283 * 3.2 + 1.3 + 0.6 * np.sin(xx / w * 2.1)); hz = np.maximum(hz, mist * ss(band, 0.55, 0.85) * ss(zn, 110, 600) * ~far)
    col = col * (1 - hz[..., None]) + haze * hz[..., None]
    # --- brush lines: outlines bold and dark close by, inner edges fine, all of it pale far away
    card = ndi.binary_dilation(cut, iterations=max(2, round(3 * s)))   # no computed line round a drawn cut-out: it has its own
    eo, ei = np.zeros((h, w), f32), np.zeros((h, w), f32)
    for dy, dx in ((0, 1), (1, 0)):
        A, B = (slice(0, h - dy), slice(0, w - dx)), (slice(dy, h), slice(dx, w)); zm = np.minimum(zn[A], zn[B]); jump = np.abs(z[A] - z[B]) / np.maximum(np.minimum(z[A], z[B]), 1e-3); ok = ~(card[A] | card[B]) & (zm < 9e4)
        o = (jump > 0.05) & ok; i = (((idx[A] != idx[B]) & (jump > 0.0012)) | ((n[A] * n[B]).sum(-1) < 0.80)) & (zm < 60) & ok & ~o; near = z[A] <= z[B]
        for e, q in ((eo, o), (ei, i)): e[A] = np.maximum(e[A], q & near); e[B] = np.maximum(e[B], q & ~near)
    wt = np.clip(1 - (zn - 6) / 34, 0, 1); dens = np.clip(1.05 - zn / 75, 0.16, 1); k = max(2, round(2.6 * s))
    pack = ndi.uniform_filter(np.maximum(eo, ei), int(15 * s) | 1); thin = np.clip(1.25 - pack * 2.0, 0.22, 1)   # tiles and lattices far away would turn into a black net
    line = np.maximum(np.maximum(ndi.grey_dilation(eo * wt, size=(k, k)), eo * dens * thin), ei * 0.62 * dens * thin)
    b = (frame // 4) % 4; press = np.clip(0.80 + 0.22 * noise(h, w, 26 * s, 26 * s, 60 + b), 0.35, 1.1)
    line = ndi.map_coordinates(line, [yy + noise(h, w, 11 * s, 11 * s, 70 + b) * 0.8 * s, xx + noise(h, w, 11 * s, 11 * s, 80 + b) * 0.8 * s], order=1, mode='nearest'); line = ndi.gaussian_filter(line * press, 0.5 * s); line[card] = 0
    wet = ndi.gaussian_filter(eo, 3 * s) * ~card; col = col * (1 - 0.16 * np.clip(wet * 2, 0, 1))[..., None]
    # --- sky, lines, colour
    op = ndi.gaussian_filter(far.astype(f32), 0.7 * s)[..., None]; kind = mood if mood in ('rain', 'snow', 'night') else 'dawn' if sky == 'dawn' else 'day'; sky_ = sky_image(h, w, s, kind, way)
    if far.any():   # smoke and spray in front of the sky: how much sky still comes through?
        T = np.clip(env / max(1e-6, float(np.percentile(env[far], 98))), 0, 1); puff = ndi.uniform_filter((far & (T < 0.985)).astype(f32), 5) > 0.75
        if puff.any(): t_ = T[..., None]; sky_ = np.where(puff[..., None], sky_ * t_ + srgb(emit / np.maximum(1 - t_, 1e-3)) * (1 - t_), sky_)
    col = col * (1 - op) + sky_ * op
    a_ = np.clip(line, 0, 1)[..., None] * 0.94; col = np.clip(col * (1 - a_) + P['ink'] * a_, 0, 1); col = col + (col * col * (3 - 2 * col) - col) * P['curve']
    if glow is not None: g = np.clip(glow, 0, 1.1)[..., None] * C(1.0, 0.60, 0.24) * 0.62; col = 1 - (1 - col) * (1 - g * (1 - 0.55 * op))
    crisp = hero | (cut & (z < 14))
    if crisp.any():   # the renderer leaves a cut-out's outline speckled: even it out in a two pixel band
        ys, xs = np.nonzero(ndi.binary_dilation(crisp, iterations=4)); q = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1); hq = crisp[q]; cq = col[q]
        band = ndi.gaussian_filter((ndi.binary_dilation(hq, iterations=2) & ~ndi.binary_erosion(hq, iterations=2)).astype(f32), 0.6)[..., None]
        sm = np.stack([ndi.gaussian_filter(ndi.percentile_filter(cq[..., i], 38, size=3), 0.55) for i in range(3)], -1); col[q] = cq * (1 - band) + sm * band
    if mood == 'rain' and not indoor:
        dk = slant(h, w, s, frame, ((11, 900, (50, 130), 1.0, 0.22, 38), (12, 230, (130, 260), 1.6, 0.34, 70)), 9)[..., None]; lt = slant(h, w, s, frame, ((13, 620, (60, 150), 1.0, 0.40, 44), (14, 170, (150, 300), 1.8, 0.46, 78)), 9)[..., None]
        col = col * (1 - dk) + C(0.20, 0.22, 0.27) * dk; col = col * (1 - lt) + C(0.90, 0.93, 0.95) * lt
    if mood == 'snow' and not indoor:   # soft flakes of a few sizes, nearer ones bigger and faster, drifting
        r2 = np.random.default_rng(77); fl = np.zeros((h, w), f32)
        for size, cnt, sp in ((0.9, 1700, 2.2), (1.7, 520, 3.6), (3.2, 110, 6.0)):
            y0, x0, ph = r2.random(cnt) * h, r2.random(cnt) * w, r2.random(cnt) * 6.283; m_ = np.zeros((h, w), f32)
            m_[((y0 + frame * sp * s) % h).astype(int), ((x0 + np.sin(ph + frame * 0.09) * 5 * size * s) % w).astype(int)] = 1; fl = np.maximum(fl, np.clip(ndi.gaussian_filter(m_, size * s) * (size * s) ** 2 * 7, 0, 1))
        col = col * (1 - fl[..., None] * 0.95) + C(0.99, 0.99, 0.985) * fl[..., None] * 0.95
    col = col * (1 + 0.012 * noise(h, w, 0.8, 0.8, 3) + 0.010 * noise(h, w, 30 * s, 30 * s, 4))[..., None]
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(out, quality=94, subsampling=0)
if __name__ == '__main__': paint(sys.argv[1], sys.argv[2], 36, *(sys.argv[3:4]))
