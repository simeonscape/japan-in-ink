"""Paints the pictures that props carry: the gold folding screen, the hanging scroll, the hand scroll, the fan, the wrapping cloth,
the koban face, the shell skin and the barrel label. All drawn here from scratch; the JPGs are committed, so a build needs no font.
    python make_paintings.py FONT.ttf        (Yuji Syuku, SIL OFL, github.com/google/fonts/tree/main/ofl/yujisyuku)"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = sys.argv[1] if len(sys.argv) > 1 else None

def noise(h, w, s, seed): n = gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), s, mode='wrap'); return n / n.std()
def ground(w, h, rgb, amt=5, seed=1): a = np.zeros((h, w, 3)) + rgb; a += (noise(h, w, 2, seed) * amt * .5 + noise(h, w, 60, seed + 1) * amt)[..., None]; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def save(im, n, q=88): im.convert('RGB').save(os.path.join(HERE, n), quality=q); print(n, im.size)
def stroke(d, pts, w0, w1, fill, press=.5):
    """A brush stroke through the points: thick where the brush presses, thin at the ends."""
    P = []
    for a, b in zip(pts, pts[1:]):
        k = max(2, int(math.dist(a, b) / 2)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    n = len(P)
    for i, (x, y) in enumerate(P): t = i / max(1, n - 1); r = (w0 + (w1 - w0) * t) * (1 - press + press * math.sin(math.pi * min(1, t * 1.15 + .08))) / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
def smooth(pts, k=14):
    out = []
    for i in range(len(pts) - 1):
        p = [pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]]
        for j in range(k): t = j / k; out.append(tuple(.5 * (2 * p[1][q] + (p[2][q] - p[0][q]) * t + (2 * p[0][q] - 5 * p[1][q] + 4 * p[2][q] - p[3][q]) * t * t + (-p[0][q] + 3 * p[1][q] - 3 * p[2][q] + p[3][q]) * t ** 3) for q in (0, 1)))
    return out + [pts[-1]]

def byobu():       # an old pine leaning over a stream, on squares of gold leaf (six panels in one picture)
    W, H = 2160, 1500; r = random.Random(3); a = np.zeros((H, W, 3)) + (214, 172, 84); a += (noise(H, W, 90, 1) * 7 + noise(H, W, 1.2, 2) * 2.5)[..., None]; S = 108
    for y in range(0, H, S):
        for x in range(0, W, S): a[y:y + S, x:x + S] += r.uniform(-7, 7); a[y:y + 3, x:x + S] -= 13; a[y:y + S, x:x + 3] -= 13
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    # stream: broad blue bands with fine gold lines running along them
    top = smooth([(2160, 830), (1800, 900), (1560, 1040), (1240, 1120), (900, 1180), (560, 1330), (330, 1500)], 24); low = [(x + 190 + 60 * math.sin(i / 25), y + 260 + i * .35) for i, (x, y) in enumerate(top)]
    d.polygon(top + low[::-1] + [(2160, 1500)], fill=(46, 74, 112)); mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(top + low[::-1], fill=255); ov = im.copy(); od = ImageDraw.Draw(ov)
    for q in range(1, 15): t = q / 15; od.line([(x1 + (x2 - x1) * t + 14 * math.sin(i / 11 + q), y1 + (y2 - y1) * t + 10 * math.sin(i / 14 + q * 1.7)) for i, ((x1, y1), (x2, y2)) in enumerate(zip(top, low))], fill=(196, 160, 88) if q % 3 else (150, 176, 196), width=4)
    im.paste(ov, mask=mask); d = ImageDraw.Draw(im); d.line(top, fill=(30, 48, 78), width=6); d.line(low, fill=(30, 48, 78), width=6)
    # green bank
    bank = smooth([(0, 1180), (180, 1130), (420, 1150), (640, 1230), (760, 1330), (640, 1500)], 18); d.polygon(bank + [(0, 1500)], fill=(74, 106, 70)); d.line(bank, fill=(38, 58, 42), width=6)
    for _ in range(420): x = r.uniform(0, 640); y = r.uniform(1190, 1490); d.ellipse((x, y, x + 9, y + 5), fill=(116, 140, 84) if r.random() < .6 else (50, 78, 54))
    # trunk and limbs
    limbs = [([(250, 1290), (330, 1080), (270, 880), (420, 700), (640, 610), (800, 470), (1010, 430)], 120, 46), ([(420, 700), (330, 560), (400, 400), (330, 260)], 62, 22), ([(700, 560), (900, 640), (1120, 620), (1330, 700)], 54, 16), ([(1000, 430), (1180, 330), (1400, 350), (1580, 290)], 44, 12), ([(290, 960), (150, 900), (40, 930)], 46, 16)]
    for pts, w0, w1 in limbs: stroke(d, smooth(pts), w0 + 10, w1 + 8, (40, 30, 26), .12)
    for pts, w0, w1 in limbs: stroke(d, smooth(pts), w0, w1, (104, 78, 60), .12)
    for pts, w0, w1 in limbs:
        P = smooth(pts)
        for i in range(0, len(P) - 1, 1):
            w = w0 + (w1 - w0) * i / len(P)
            for _ in range(3): u = r.uniform(-.42, .42) * w; x, y = P[i][0] + u * r.uniform(.6, 1), P[i][1] + u; d.arc((x - 13, y - 9, x + 13, y + 9), r.randint(150, 220), r.randint(300, 390), fill=(58, 42, 36) if r.random() < .75 else (160, 128, 92), width=3)
    pads = [(330, 225, 210, 82), (190, 380, 170, 66), (520, 370, 170, 66), (90, 880, 150, 60), (800, 400, 200, 74), (1040, 330, 190, 72), (1300, 270, 210, 76), (1580, 250, 190, 66), (1180, 560, 190, 66), (1400, 660, 180, 62), (640, 540, 130, 48), (960, 590, 140, 48)]
    for cx, cy, w, h in pads:
        for q in range(7): x = cx + (q - 3) / 3 * w * .72; y = cy - math.cos((q - 3) / 3 * 1.35) * h * .35; d.ellipse((x - w * .36, y - h * .62, x + w * .36, y + h * .62), fill=(28, 58, 46))
        for _ in range(int(w * 1.5)):
            u = r.uniform(-1, 1); x = cx + u * w; y = cy + r.uniform(-1, .55) * h * math.sqrt(max(0, 1 - u * u)); c = r.choice([(52, 96, 70), (40, 80, 60), (84, 124, 78), (20, 44, 38)]); L = r.uniform(16, 26)
            for k in range(-3, 4): b = -math.pi / 2 + k * .27; d.line((x, y, x + math.cos(b) * L, y + math.sin(b) * L), fill=c, width=2)
    # drifting gold clouds with raised edges, sun behind them
    d.ellipse((1760, 90, 1980, 310), fill=(178, 54, 40), outline=(120, 34, 28), width=5)
    for cx, cy, s in ((1850, 330, 1.0), (1560, 470, .8), (620, 90, .9), (60, 620, .8), (1180, 890, .9), (1980, 620, .8)):
        B = [(cx + dx * s, cy + dy * s, R * s) for dx, dy, R in ((-230, 20, 52), (-130, -14, 74), (0, -30, 88), (120, 0, 78), (230, 26, 50), (330, 34, 34), (-320, 34, 34))]
        for x, y, R in B: d.ellipse((x - R - 6, y - R * .62 - 6, x + R + 6, y + R * .62 + 6), fill=(150, 108, 44))
        for x, y, R in B: d.ellipse((x - R, y - R * .62, x + R, y + R * .62), fill=(236, 200, 112))
        for x, y, R in B: d.ellipse((x - R * .8, y - R * .5, x + R * .74, y + R * .36), fill=(242, 210, 128))
    save(im, 'byobu.jpg')

def ranges(h, w, layers, seed, paper):   # misty ink mountains: each ridge darkest at its crest, melting into fog below
    a = np.zeros((h, w)) + 0.; yy = np.arange(h)[:, None]
    for q, (base, amp, dark, fog, sx) in enumerate(layers):
        rr = np.random.default_rng(seed + q); f = sum(np.convolve(rr.standard_normal(w + 400), np.hanning(int(sx / 2 ** o)) / (sx / 2 ** o), 'same')[200:200 + w] * (1.9 * 2 ** (-o * .85)) for o in range(5)); f = (f - f.min()) / np.ptp(f)
        crest = base - f * amp; depth = yy - crest[None]; tex = noise(h, w, 2.2, seed + 40 + q) * .10 + noise(h, w, 9, seed + 60 + q) * .10; wash = np.clip(1 - depth / fog, 0, 1) ** 1.3 * dark * (1 + tex * 1.5); on = np.clip(depth / 2.5, 0, 1); a = a * (1 - on * np.clip(1 - depth / (fog * 2.4), 0.0, 1) * .92) + wash * on; a += np.exp(-(depth / 3.0) ** 2) * dark * .35 * (tex > -.05)
    return a
def scroll():
    W, H = 700, 1900; pap = np.array(ground(W, H, (232, 220, 192), 4, 5)).astype(float); ink = ranges(H, W, [(560, 330, .30, 330, 260), (820, 420, .55, 330, 210), (1180, 330, .72, 260, 170), (1520, 170, .92, 230, 190)], 21, pap)
    im = Image.fromarray((pap * (1 - ink[..., None] * np.array([.86, .82, .74]))).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(8); K = (44, 42, 44)
    d.ellipse((470, 120, 580, 230), fill=(240, 231, 208), outline=(178, 168, 146), width=2)
    def pine(x, y, s):
        stroke(d, smooth([(x, y), (x + 9 * s, y - 60 * s), (x - 7 * s, y - 120 * s), (x + 6 * s, y - 175 * s)]), 13 * s, 5 * s, K, .1)
        for q in range(6):
            yy = y - (58 + q * 24) * s; w = (60 - q * 7) * s; sd = 1 if q % 2 else -1; cx = x + sd * w * .45
            for _ in range(int(70 * s)): u = r.uniform(-1, 1); px = cx + u * w * .8; py = yy + r.uniform(-9, 6) * s; d.line((px, py, px + r.uniform(-9, 9) * s, py - r.uniform(6, 15) * s), fill=(40, 46, 44), width=2)
    pine(150, 1500, 1.5); pine(225, 1535, 1.0); pine(80, 1560, 1.15)
    d.polygon([(330, 1470), (440, 1395), (560, 1470)], fill=(70, 62, 58)); d.rectangle((360, 1470, 530, 1530), fill=(206, 192, 162), outline=K, width=3); [d.line((360 + k * 28, 1470, 360 + k * 28, 1530), fill=K, width=3) for k in range(1, 6)]
    for q in range(26): y = 1650 + q * 8; x = r.uniform(120, 600); L = r.uniform(40, 170); d.line((x - L / 2, y, x + L / 2, y + r.uniform(-1.5, 1.5)), fill=(150, 146, 134), width=2)
    b = smooth([(400, 1716), (450, 1742), (530, 1742), (590, 1708)]); d.polygon(b + [(400, 1716)], fill=(66, 58, 54)); d.polygon([(470, 1718), (486, 1676), (506, 1718)], fill=(120, 104, 80)); d.ellipse((480, 1664, 500, 1682), fill=(176, 150, 96)); d.line((560, 1722, 610, 1650), fill=K, width=4)
    for _ in range(5): x, y = 330 + r.uniform(-90, 90), 330 + r.uniform(-30, 30); d.arc((x - 16, y - 6, x, y + 10), 200, 340, fill=(96, 92, 88), width=3); d.arc((x, y - 6, x + 16, y + 10), 200, 340, fill=(96, 92, 88), width=3)
    if FONT:
        f = ImageFont.truetype(FONT, 46); [d.text((86, 150 + k * 52), ch, font=f, fill=K, anchor='mm') for k, ch in enumerate('山高月小')]; f2 = ImageFont.truetype(FONT, 26); d.rectangle((66, 372, 108, 414), fill=(176, 48, 38)); d.text((87, 393), '山', font=f2, fill=(238, 224, 196), anchor='mm')
    save(im, 'scroll.jpg')
def handscroll():     # the opening lines of the Tale of the Heike (13th century), in columns from right to left
    W, H = 1500, 1000; im = ground(W, H, (234, 222, 194), 4, 9); d = ImageDraw.Draw(im)
    if FONT:
        r = random.Random(2)
        for c, line in enumerate(('祇園精舎の鐘の聲', '諸行無常の響きあり', '沙羅雙樹の花の色', '盛者必衰の理を', 'あらはす', '驕れる人も久しからず', '只春の夜の夢の如し')):
            x = W - 130 - c * 185
            for k, ch in enumerate(line): f = ImageFont.truetype(FONT, r.randint(80, 94)); d.text((x + r.uniform(-6, 6), 110 + k * 86), ch, font=f, fill=(34, 32, 36) if (k + c) % 5 else (74, 70, 72), anchor='mm')
        d.rectangle((60, 800, 130, 870), fill=(176, 48, 38))
    save(im, 'handscroll.jpg')
def fan():            # polar picture: x along the arc, y from the rivet outwards
    W, H = 1200, 520; im = ground(W, H, (222, 182, 96), 7, 13); d = ImageDraw.Draw(im)
    for k in range(0, W, 60): [d.line((k, 0, k, H), fill=(196, 154, 74), width=2)]
    d.ellipse((760, 70, 980, 250), fill=(186, 50, 38))
    for row in range(9):       # overlapping waves (seigaiha)
        for q in range(-1, 26): cx = q * 100 + (row % 2) * 50 - 400; cy = 350 + row * 27; R = 54; [d.ellipse((cx - R * t, cy - R * t * .8, cx + R * t, cy + R * t * .8), fill=c) for t, c in ((1, (240, 236, 220)), (.9, (44, 78, 124)), (.66, (240, 236, 220)), (.57, (60, 98, 146)), (.32, (240, 236, 220)), (.22, (44, 78, 124)))] if cx < 760 - row * 20 + 260 else None
    for x, y, s in ((560, 170, 1), (420, 110, .8), (650, 100, .7)): stroke(d, smooth([(x - 60 * s, y - 20 * s), (x - 20 * s, y - 26 * s), (x, y), (x + 22 * s, y - 28 * s), (x + 62 * s, y - 18 * s)]), 12 * s, 9 * s, (250, 248, 238), .6); d.line((x, y, x + 34 * s, y + 6), fill=(40, 40, 44), width=5)
    save(im, 'fan.jpg')
def asanoha():        # hemp-leaf pattern, dyed white on indigo; tiles
    s = 100; w, h = int(round(s * math.sqrt(3))) * 3, s * 3; im = Image.new('RGB', (w * 2, h * 2), (44, 60, 98)); d = ImageDraw.Draw(im); dx = w * 2 / 6
    def tri(a, b, c): g = tuple((a[i] + b[i] + c[i]) / 3 for i in (0, 1)); [d.line((*p, *q), fill=(226, 224, 214), width=5) for p, q in ((a, b), (b, c), (c, a), (a, g), (b, g), (c, g))]
    for i in range(-1, 8):
        for j in range(-1, 8): x = i * dx; y = (j + (i % 2) * .5) * 100; a, b, c, e = (x, y), (x, y + 100), (x + dx, y + 50), (x + dx, y - 50); tri(a, b, c); tri(a, c, e)
    a = np.array(im.filter(ImageFilter.GaussianBlur(1))).astype(float); a += (noise(*a.shape[:2], 2, 3) * 4)[..., None]; save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'asanoha.jpg')
def koban():          # oval gold plate: chiselled ridges, fan-shaped frames with a paulownia crest, 'one ryo' and the mint master's name
    W, H = 640, 1160; h = np.zeros((H, W)); y = np.arange(H)[:, None]; x = np.arange(W)[None]; h += .35 * np.abs(((y + 5 * np.sin(x / 40.)) / 15.) % 1 - .5) * 2 + noise(H, W, 6, 3) * .04; st = Image.new('L', (W, H), 0); d = ImageDraw.Draw(st)
    for cy, s in ((190, -1), (970, 1)):
        d.pieslice((180, cy - 130, 460, cy + 150) if s < 0 else (180, cy - 150, 460, cy + 130), 215 if s < 0 else 35, 325 if s < 0 else 145, fill=120, outline=255, width=9)
        for px, k in ((282, .8), (320, 1.1), (358, .8)): [d.ellipse((px - 9 * k, cy + s * (-q * 0 + 40 + q * 15) * -1 * 1 - 9 * k, px + 9 * k, cy + s * (40 + q * 15) * -1 + 9 * k), fill=255) for q in range(3)]
        d.ellipse((285, cy - s * 30 - 18, 355, cy - s * 30 + 18), fill=255)
    if FONT:
        for (cx, cy), t, z in (((320, 420), '壹', 150), ((320, 570), '兩', 150), ((320, 735), '光', 92), ((320, 825), '次', 92)): d.text((cx, cy), t, font=ImageFont.truetype(FONT, z), fill=255, anchor='mm')
        d.rounded_rectangle((235, 335, 405, 655), 18, outline=230, width=8)
    h += gaussian_filter(np.array(st) / 255., 1.6) * .75; gy, gx = np.gradient(gaussian_filter(h, 1.2)); lit = np.clip(-(gx * .6 + gy) * 5, -1, 1); a = np.zeros((H, W, 3)) + (222, 178, 76); a += (lit * 46)[..., None] * (1, .95, .7) + (noise(H, W, 70, 6) * 6)[..., None]; a[gaussian_filter(np.array(st) / 255., 1) > .5] -= (30, 34, 26); save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'koban.jpg', 92)
def shell():          # triton shell skin: x runs along the spiral, y across a whorl
    W, H = 2400, 200; a = np.zeros((H, W, 3)) + (240, 224, 196); n = noise(H, W, 9, 4); y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None]; sc = np.sin(x * 260 + np.sin(y * 9) * 1.6 + n * .5) * np.sin(y * 20 + n * .4)
    k = np.clip((sc - .25) * 3, 0, 1)[..., None]; a = a * (1 - k * .8) + np.array((146, 84, 54)) * k * .8; k2 = np.clip((np.sin(y * 62) - .75) * 3, 0, 1)[..., None] * .35; a = a * (1 - k2) + np.array((176, 128, 92)) * k2; save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'shell.jpg')
def label():          # sake barrel front: long-life character over a red sun and pines (no real brand)
    W, H = 900, 720; im = ground(W, H, (240, 232, 212), 3, 17); d = ImageDraw.Draw(im); d.rectangle((14, 14, W - 14, H - 14), outline=(44, 70, 112), width=16); d.ellipse((230, 110, 670, 550), fill=(190, 50, 38)); r = random.Random(4)
    for cx, cy, w in ((160, 590, 130), (330, 630, 150), (560, 630, 150), (740, 590, 130)):
        d.ellipse((cx - w * .8, cy - 38, cx + w * .8, cy + 34), fill=(34, 66, 52))
        for _ in range(220): x = cx + r.uniform(-1, 1) * w * .85; y = cy + r.uniform(-40, 20); d.line((x, y, x + r.uniform(-14, 14), y - 22), fill=r.choice([(60, 104, 76), (26, 52, 42), (92, 130, 84)]), width=3)
    if FONT: d.text((450, 325), '壽', font=ImageFont.truetype(FONT, 380), fill=(30, 28, 32), anchor='mm', stroke_width=5, stroke_fill=(30, 28, 32)); [d.text((790, 110 + k * 92), c, font=ImageFont.truetype(FONT, 84), fill=(30, 28, 32), anchor='mm') for k, c in enumerate('清酒')]; [d.text((112, 110 + k * 92), c, font=ImageFont.truetype(FONT, 84), fill=(30, 28, 32), anchor='mm') for k, c in enumerate('上々')]
    save(im, 'label.jpg')
def tomoe(im, cx, cy, R, col, ring=True):     # three commas chasing each other, the crest of shrine drums
    S = 4; n = int(R * 2.3) * S; m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m); c = n / 2; r = R * S
    for k in range(3):
        a0 = k * 2 * math.pi / 3 - .6; pts = [(a0 + t * 2.35, .43 + .47 * min(1, t * 1.5) * (1 if t < 1 else 1), .30 * (1 - t) ** .8) for t in [i / 60 for i in range(61)]]
        for a, q, w in pts: x, y, w = c + math.cos(a) * r * q * .92, c + math.sin(a) * r * q * .92, r * (w * .86 + .012); d.ellipse((x - w, y - w, x + w, y + w), fill=255)
    if ring: d.ellipse((c - r, c - r, c + r, c + r), outline=255, width=int(r * .07))
    m = m.resize((n // S, n // S), Image.LANCZOS); im.paste(Image.new('RGB', m.size, col), (int(cx - m.width / 2), int(cy - m.height / 2)), m)
def crests():
    im = ground(800, 800, (232, 214, 178), 4, 31); d = ImageDraw.Draw(im); tomoe(im, 400, 400, 235, (32, 28, 32), False); a = np.array(im).astype(float); yy, xx = np.mgrid[0:800, 0:800]; q = np.hypot(xx - 400, yy - 400) / 400; a *= (1 - .16 * np.clip((q - .72) / .28, 0, 1))[..., None]; save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'drumskin.jpg')
    W, H = 1800, 760; im = ground(W, H, (244, 226, 176), 3, 33); d = ImageDraw.Draw(im); [tomoe(im, x, 390, 180, (178, 44, 36)) for x in (450, 1350)]; f = ImageFont.truetype(FONT, 190) if FONT else None
    if f: [d.text((x, 290 + k * 210), ch, font=f, fill=(34, 30, 34), anchor='mm', stroke_width=3, stroke_fill=(34, 30, 34)) for x in (0, 900, 1800) for k, ch in enumerate('祭禮')]
    a = np.array(im).astype(float); y = np.arange(H)[:, None]; r = (y % 38) / 38; a *= (1 - .20 * np.exp(-((r - .5) / .10) ** 2) + .05 * np.cos(r * 6.283))[..., None]; save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'chochin.jpg')
    W, H = 300, 1500; im = ground(W, H, (238, 232, 216), 3, 35); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 210), fill=(172, 46, 38)); d.rectangle((0, 236, W, 250), fill=(172, 46, 38)); [tomoe(im, 150, y, 112, (34, 32, 40)) for y in (430, 730, 1030)]; d.rectangle((0, 1360, W, 1500), fill=(44, 62, 100)); a = np.array(im).astype(float) + (noise(H, W, (1, 14), 6) * 5)[..., None]; save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'banner.jpg')
    W, H = 300, 760; im = ground(W, H, (240, 232, 212), 3, 37); d = ImageDraw.Draw(im); d.rectangle((14, 14, W - 14, H - 14), outline=(60, 54, 56), width=5)
    if FONT: [d.text((150, 150 + k * 230), c, font=ImageFont.truetype(FONT, 200), fill=(30, 28, 32), anchor='mm', stroke_width=2, stroke_fill=(30, 28, 32)) for k, c in enumerate('大福帳')]
    save(im, 'ledger.jpg')
def boards():
    def wood(W, H, rgb, seed): a = np.zeros((H, W, 3)) + rgb; y = noise(H, W, (60, 5), seed) * 7 + noise(H, W, (30, 1.2), seed + 1) * 4; a += y[..., None] * (1, .92, .8); return Image.fromarray(a.clip(0, 255).astype('uint8'))
    im = wood(500, 1640, (206, 168, 118), 3); d = ImageDraw.Draw(im)
    if FONT: [d.text((250, 330 + k * 400), c, font=ImageFont.truetype(FONT, 370), fill=(28, 24, 26), anchor='mm', stroke_width=5, stroke_fill=(28, 24, 26)) for k, c in enumerate('御休處')]; d.rectangle((190, 1410, 310, 1530), fill=(182, 48, 38)); d.text((250, 1470), '茶', font=ImageFont.truetype(FONT, 100), fill=(240, 226, 200), anchor='mm')
    save(im, 'sign.jpg')
    # votive plaque: a black horse at a gallop, drawn with the brush, and a wish down the side
    W, H = 640, 440; im = wood(W, H, (218, 184, 134), 9); d = ImageDraw.Draw(im); K = (36, 32, 36); body = smooth([(150, 215), (190, 165), (265, 170), (335, 165), (385, 120), (420, 78), (455, 62), (470, 78), (510, 112), (505, 132), (462, 126), (440, 150), (420, 205), (385, 245), (300, 250), (215, 262), (165, 262), (150, 215)], 12); d.polygon(body, fill=K)
    for pts, a, b in (([(180, 235), (150, 285), (185, 320), (140, 372)], 40, 13), ([(215, 245), (225, 295), (285, 322), (262, 372)], 38, 13), ([(385, 225), (440, 262), (425, 312), (462, 330)], 34, 12), ([(360, 235), (375, 292), (345, 330), (372, 368)], 34, 12)): stroke(d, smooth(pts), a, b, K, .1)
    for q in range(9): stroke(d, smooth([(405 - q * 8, 88 + q * 11), (372 - q * 9, 78 + q * 9), (338 - q * 8, 98 + q * 9)]), 9, 3, K, .5)
    for q in range(8): stroke(d, smooth([(160, 200 + q * 3), (110 - q * 3, 180 + q * 9), (72 + q * 5, 230 + q * 13)]), 10, 3, K, .5)
    d.polygon([(265, 150), (335, 150), (345, 235), (262, 238)], fill=(182, 48, 38)); d.line([(268, 170), (340, 170)], fill=(236, 206, 120), width=6); d.line([(440, 88), (490, 122)], fill=(182, 48, 38), width=7); d.ellipse((456, 80, 466, 90), fill=(240, 230, 210))
    if FONT: [d.text((582, 90 + k * 78), c, font=ImageFont.truetype(FONT, 72), fill=K, anchor='mm') for k, c in enumerate('奉納')]; d.text((582, 330), '午', font=ImageFont.truetype(FONT, 58), fill=(182, 48, 38), anchor='mm')
    save(im, 'ema.jpg')
    W, H = 500, 300; im = wood(W, H, (150, 116, 82), 15); d = ImageDraw.Draw(im)        # front of the offering box
    if FONT: [d.text((350 - k * 200, 150), c, font=ImageFont.truetype(FONT, 185), fill=(30, 26, 28), anchor='mm', stroke_width=3, stroke_fill=(30, 26, 28)) for k, c in enumerate('奉納')]
    save(im, 'saisen.jpg')
    im = ground(300, 300, (240, 232, 212), 3, 41); d = ImageDraw.Draw(im); d.rectangle((10, 10, 290, 290), outline=(182, 48, 38), width=10)
    if FONT: d.text((150, 150), '酒', font=ImageFont.truetype(FONT, 220), fill=(30, 28, 32), anchor='mm', stroke_width=3, stroke_fill=(30, 28, 32))
    save(im, 'sake.jpg')
if __name__ == '__main__': [f() for f in (byobu, scroll, handscroll, fan, asanoha, koban, shell, label, crests, boards)]
