# Run with the Python that has bpy (see README).
# python shots.py <set> still [res]   -> one still per angle + labelled sheet  blender/out/<set>/sheet.jpg
# python shots.py <set> anim [a,b,c]  -> each angle 3 s at 1080x1920, ink pass, demo clip blender/out/<set>/<set>_demo.mp4
import sys, subprocess, os, importlib.util, glob
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
S, mode = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', S)
SET = os.path.join(HERE, 'sets', f'{S}.py')
src = open(SET).read()
shots = eval(src[src.index('SHOTS = {') + 8: src.index('\n}\n', src.index('SHOTS = {')) + 2].replace('KEEP', 'None'))
names = list(shots)
PY = sys.executable
sys.path.insert(0, HERE)

def post(args):
    from ink_post import ink
    ink(*args); return args[1]

if mode == 'still':
    res = sys.argv[3] if len(sys.argv) > 3 else '540'
    for n in names:
        subprocess.run([PY, '-W', 'ignore', SET, '--shot', n, '--frames', '72', '--still', '--frame', '36', '--res', res, '--samples', '4', '--out', OUT], check=True, capture_output=True)
    jobs = [(f'{OUT}/{n}/still_0036.exr', f'{OUT}/{n}/still.jpg', 36) for n in names]
    with ProcessPoolExecutor(3) as ex: list(ex.map(post, jobs))
    w, h = 360, 640; sheet = Image.new('RGB', (w * len(names), h + 40), (250, 247, 240)); d = ImageDraw.Draw(sheet)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    except Exception: f = None
    for i, n in enumerate(names):
        sheet.paste(Image.open(f'{OUT}/{n}/still.jpg').resize((w, h)), (i * w, 40)); d.text((i * w + 10, 8), n, fill=(30, 30, 30), font=f)
    sheet.save(f'{OUT}/sheet.jpg', quality=88); print('sheet', f'{OUT}/sheet.jpg')
else:
    pick = sys.argv[3].split(',') if len(sys.argv) > 3 else names
    os.makedirs(f'{OUT}/demo', exist_ok=True); k = 0
    for n in pick:
        subprocess.run([PY, '-W', 'ignore', SET, '--shot', n, '--frames', '72', '--anim', '--res', '1080', '--samples', '5', '--out', OUT], check=True, capture_output=True)
        jobs = [(f'{OUT}/{n}/f_{f:04d}.exr', f'{OUT}/{n}/{f:04d}.jpg', f) for f in range(1, 73)]
        with ProcessPoolExecutor(3) as ex: list(ex.map(post, jobs))
        for f in range(1, 73):
            k += 1; os.replace(f'{OUT}/{n}/{f:04d}.jpg', f'{OUT}/demo/{k:04d}.jpg')
        for e in glob.glob(f'{OUT}/{n}/f_*.exr'): os.remove(e)
        print('shot done', n, flush=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{OUT}/demo/%04d.jpg', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/{S}_demo.mp4'], check=True)
    print('demo', f'{OUT}/{S}_demo.mp4')
