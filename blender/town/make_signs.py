"""Brush-lettered sign textures for the town (shop boards, noren curtains, banners), drawn with PIL.
Needs a brush font with kanji, e.g. Yuji Syuku (SIL OFL, github.com/google/fonts/tree/main/ofl/yujisyuku):
    python blender/town/make_signs.py /path/YujiSyuku-Regular.ttf
Writes blender/town/signs/<kind>_<key>.png. The PNGs are committed, so a town build does not need the font."""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'signs')
# key: text. Vertical boards stand by the door; plaques hang over it (read right to left, as in Edo).
BOARDS = {
    'kusuri': '薬種', 'sake': '酒', 'kome': '米', 'yu': 'ゆ', 'yado': '旅籠', 'soba': '二八蕎麦', 'gofuku': '呉服',
    'hon': '書物', 'cha': '御茶', 'isha': '本道医', 'terakoya': '手習指南', 'abura': '油', 'shio': '塩', 'kashi': '御菓子',
    'kasa': '傘', 'sakana': '魚', 'yaoya': '八百屋', 'tofu': '豆腐', 'kami': '紙', 'sumi': '炭', 'shichi': '質',
    'ryogae': '両替', 'dango': '団子', 'sushi': 'すし', 'unagi': '蒲焼', 'geta': '下駄', 'tabako': '煙草',
    'nishikie': '錦絵', 'daiku': '大工', 'kanamono': '金物', 'tsuchi': '瀬戸物', 'kago': '駕籠', 'bannya': '自身番',
    'bugyo': '奉行所', 'shibai': '芝居', 'yojo': '養生所', 'tenugui': '手拭',
}
NOREN = {'yu': 'ゆ', 'sake': '酒', 'soba': 'そば', 'kome': '米', 'kusuri': '薬', 'cha': '茶', 'mon1': '◯', 'mon2': '井',
         'mon3': '山', 'mon4': '丸', 'yado': '宿', 'gofuku': '越', 'shichi': '質', 'dango': '団'}
NOBORI = {'inari': ('正一位稲荷大明神', 'red'), 'oiri': ('大入', 'white'), 'shibai': ('大芝居', 'white'), 'hono': ('奉納', 'white'),
          'cha': ('御休処', 'red'), 'dango': ('名物団子', 'white'), 'soba': ('手打蕎麦', 'indigo')}

INK = (28, 26, 24); WOOD = (204, 184, 148); WOOD2 = (176, 150, 112); PAPER = (240, 234, 220); INDIGO = (52, 66, 96); RED = (176, 62, 44)

def brush(draw, xy, text, font, fill):
    draw.text(xy, text, font=font, fill=fill, anchor='mm')

def grainy(im, seed, amt=10):
    r = random.Random(seed); px = im.load(); w, h = im.size
    for y in range(h):
        k = r.randint(-amt, amt)
        for x in range(0, w, 1):
            c = px[x, y]
            if len(c) == 4 and c[3] == 0: continue
            px[x, y] = tuple(max(0, min(255, v + k)) for v in c[:3]) + tuple(c[3:])
    return im

def board(key, text, font_path, vertical=True):
    n = len(text); W, H = (180, 120 + 150 * n) if vertical else (130 + 150 * n, 200)
    im = Image.new('RGBA', (W, H), WOOD + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=WOOD2 + (255,), width=12); d.rectangle([12, 12, W - 13, H - 13], outline=(120, 98, 72, 255), width=3)
    f = ImageFont.truetype(font_path, 130)
    for i, ch in enumerate(text):
        if vertical: brush(d, (W / 2, 70 + 150 * i + 75), ch, f, INK)
        else: brush(d, (W - 65 - 150 * i - 75, H / 2), ch, f, INK)  # right to left
    grainy(im, hash(key) % 1000, 6).save(os.path.join(OUT, f'{"board" if vertical else "plaque"}_{key}.png'))

def noren(key, text, font_path):
    W, H = 420, 300; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = INDIGO if key not in ('yu', 'sake') else ((150, 60, 46) if key == 'yu' else INDIGO)
    for k in range(3): d.rectangle([k * W // 3 + 3, 0, (k + 1) * W // 3 - 4, H - 1], fill=col + (255,))
    f = ImageFont.truetype(font_path, 170)
    if text in '◯':
        d.ellipse([W / 2 - 80, H / 2 - 80, W / 2 + 80, H / 2 + 80], outline=PAPER + (255,), width=22)
    else: brush(d, (W / 2, H / 2 + 10), text, f, PAPER)
    for k in (1, 2): d.rectangle([k * W // 3 - 4, 0, k * W // 3 + 3, H], fill=(0, 0, 0, 0))
    grainy(im, hash(key) % 997, 8).save(os.path.join(OUT, f'noren_{key}.png'))

def nobori(key, text, colour, font_path):
    n = len(text); W, H = 170, 160 + 140 * n
    bg = {'red': RED, 'white': PAPER, 'indigo': INDIGO}[colour]; fg = PAPER if colour != 'white' else INK
    im = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font_path, 120)
    for i, ch in enumerate(text): brush(d, (W / 2, 90 + 140 * i + 50), ch, f, fg)
    for y in range(0, 60, 20): d.rectangle([0, y, 14, y + 10], fill=(60, 50, 40, 255))  # pole loops
    grainy(im, hash(key) % 991, 8).save(os.path.join(OUT, f'nobori_{key}.png'))

def paper_notice(font_path):
    W, H = 300, 420; im = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(im); f = ImageFont.truetype(font_path, 44)
    lines = ['定', '一 火の用心', '一 喧嘩口論', '　 堅く停止', '一 捨て子', '　 致す間敷']
    for j, ln in enumerate(lines):  # vertical columns, right to left
        for i, ch in enumerate(ln): brush(d, (W - 40 - j * 46, 40 + i * 48), ch, f, INK)
    grainy(im, 5, 6).save(os.path.join(OUT, 'notice.png'))

if __name__ == '__main__':
    fp = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for k, t in BOARDS.items(): board(k, t, fp, True)
    for k in ('yado', 'gofuku', 'ryogae', 'kusuri', 'shibai', 'bugyo', 'yojo', 'terakoya', 'hon', 'cha', 'sake', 'kome'): board(k, BOARDS[k], fp, False)
    for k, t in NOREN.items(): noren(k, t, fp)
    for k, (t, c) in NOBORI.items(): nobori(k, t, c, fp)
    paper_notice(fp)
    print(len(os.listdir(OUT)), 'sign textures in', OUT)
