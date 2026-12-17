"""Shot list for the sample Short 'He Lent Umbrellas to Total Strangers' (episodes/sample-umbrellas), filmed in the town.
Writes the film.json that blender/film/film.py renders. Shot times come from the episode's words.json, one shot per
episode shot (same words). The story is set on the south avenue: his cloth shop (the kimono shop with the 越 noren) on the
west side at x -10, y -432.5, front at x -4.6; its open room: earth floor (z 0.24) to x -5.9, tatami (z 0.48) to x -8.2.

    python blender/film/umbrellas_shots.py episodes/sample-umbrellas film_umbrellas.json
"""
import sys, json, re, random
ep_dir, out = sys.argv[1], sys.argv[2]
ep = json.load(open(f'{ep_dir}/episode.json')); W = json.load(open(f'{ep_dir}/words.json'))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
st = []; wi = 0
for s in ep['shots']:
    st.append(W[wi]['start']); wi += len([t for t in s['words'].split() if norm(t)])
st.append(W[-1]['end'] + 0.8)

D, T = 0.24, 0.48   # earth floor and tatami heights in the shop
def C(who, pose, at, **kw): return dict(who=who, pose=pose, at=at, **kw)
EAST, WEST = [1, 0], [-1, 0]
r = random.Random(4)
def walkers(n, y0, y1, xs=(-3.2, 3.2), seed=1, names=('w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'man', 'woman2'), dist=4.5):
    """Townspeople with his umbrellas walking up and down the avenue (for the wide and aerial shots)."""
    rr = random.Random(seed); out = []
    for i in range(n):
        x = rr.uniform(*xs); y = rr.uniform(y0, y1); d = rr.choice([-1, 1]); dx = rr.uniform(-0.6, 0.6)
        out.append(C(names[i % len(names)], 'walk_h', [x, y], to=[x + dx, y + d * dist], hold='open', phase=rr.randrange(24)))
    return out

shots = [
 # 0 cold open: under his eave he hands a stranger an umbrella in the downpour
 dict(group='avenue_rain', lens=24, cam=[[0, [-0.2, -436.9, 1.15], [-4.3, -433.0, 1.45]], [1, [-0.8, -436.3, 1.15], [-4.3, -433.0, 1.5]]],
      cast=[C('mitsui', 'give_h', [-5.0, -433.5, D], hold='open', face='woman'), C('woman', 'shock', [-3.6, -432.6], face='mitsui')], keep_clear=[[-2.8, -431, 1.6]]),
 # 1 the street in the rain, his clerk handing them out, people walking off under them
 dict(group='avenue_rain', lens=24, cam=[[0, [0.4, -452.0, 2.4], [-0.4, -426.0, 1.3]], [1, [0.5, -456.0, 2.9], [-0.4, -426.0, 1.2]]],
      cam_clear=3.0, cast=[C('clerk', 'give_h', [-2.2, -444.6], hold='open', face='samurai'), C('samurai', 'hold_h', [-1.1, -445.6], hold='open', face='clerk'),
            C('kid', 'walk_h', [1.8, -444.6], to=[2.6, -441.8], hold='open'), C('fish', 'walk_h', [2.6, -439.6], to=[1.8, -443.0], hold='open', phase=9)]),
 # 2 night: the old shop burning
 dict(group='night_fire', lens=20, cam=[[0, [2.5, 99.4, 1.0], [-2.0, 125.0, 3.6]], [1, [2.3, 100.6, 1.05], [-2.0, 125.0, 3.8]]],
      cast=[C('mitsui', 'shock', [0.6, 106.0], face=[-1, 1]), C('clerk', 'scared', [2.4, 107.6], face=[-1, 1])], props=[dict(kind='fire', at=[-3.0, 112.5, 0], w=7.0)], keep_clear=[[-3.0, 112.5, 5.0]]),
 # 3 his face in the firelight
 dict(group='night_fire', lens=30, cam=[[0, [2.2, 103.0, 0.95], [0.5, 106.2, 1.55]], [1, [1.9, 103.7, 1.0], [0.5, 106.2, 1.6]]],
      cast=[C('mitsui', 'shock', [0.6, 106.0], face=[1, -1])], props=[dict(kind='fire', at=[-3.0, 112.5, 0], w=7.0)], keep_clear=[[-3.0, 112.5, 5.0]]),
 # 4 crane down over the city onto the avenue where he reopens
 dict(group='aerial_day', lens=24, zscale=4, cam=[[0, [-40, -495, 36], [-3, -432, 0]], [1, [-26, -470, 19], [-4, -433, 1]]],
      cast=[C('mitsui', 'walk', [-1.0, -438.0], to=[-1.6, -434.8]), C('clerk', 'walk', [-0.2, -438.6], to=[-0.8, -435.4], phase=6)]),
 # 5 his new shop on the avenue: he waits inside
 dict(group='avenue_day', lens=26, cam=[[0, [1.0, -437.0, 1.4], [-6.5, -432.6, 1.3]], [1, [1.0, -434.4, 1.4], [-6.5, -432.2, 1.3]]],
      cast=[C('mitsui', 'think', [-6.4, -432.0, T], face=EAST), C('clerk', 'stand', [-7.3, -433.6, T], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 6 money changers next door
 dict(group='avenue_day', lens=30, cam=[[0, [-1.0, -442.3, 1.25], [-6.5, -440.4, 1.15]], [1, [-2.0, -441.5, 1.25], [-6.5, -440.4, 1.15]]],
      cast=[C('changer', 'talk', [-6.4, -440.6, T], face=EAST)]),
 # 7 doctors up the street
 dict(group='avenue_day', lens=30, cam=[[0, [-1.0, -422.2, 1.2], [-6.4, -420.2, 1.3]], [1, [-1.9, -421.5, 1.25], [-6.4, -420.2, 1.3]]],
      cast=[C('doctor', 'think', [-6.3, -420.4, T], face=EAST)]),
 # 8 the old drapers across the street glare at him
 dict(group='avenue_day', lens=20, cam=[[0, [5.8, -438.8, 1.7], [-1.6, -432.1, 1.3]], [1, [5.4, -437.8, 1.6], [-1.6, -431.6, 1.3]]],
      cast=[C('rival', 'angry', [3.0, -435.2], face=WEST), C('rival2', 'point', [2.1, -436.6], face=WEST), C('mitsui', 'stand', [-5.3, -433.5, D], face=EAST)], cam_clear=1.0),
 # 9 inside his shop looking out: cash, one fixed price
 dict(group='avenue_day', lens=20, cam=[[0, [-7.9, -435.7, 1.25], [-3.0, -430.6, 1.1]], [1, [-7.6, -434.8, 1.3], [-3.0, -430.8, 1.1]]],
      cast=[C('mitsui', 'talk', [-6.2, -432.2, T], face='woman'), C('woman', 'give_h', [-4.9, -431.4, D], face='mitsui')], cam_clear=0.6),
 # 10 anyone can walk in
 dict(group='avenue_day', lens=24, cam=[[0, [2.6, -427.4, 1.5], [-6.0, -433.0, 1.2]], [1, [2.3, -429.0, 1.5], [-6.0, -433.0, 1.2]]],
      cast=[C('woman', 'walk', [-1.4, -430.0], to=[-4.2, -431.6]), C('man', 'stand', [-2.0, -434.4], face=WEST), C('mitsui', 'wave', [-5.6, -433.5, D], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 11 a rival strolls past the empty shop (tracking with him)
 dict(group='avenue_day', lens=26, cam=[[0, [2.6, -437.4, 1.4], [-4.0, -435.0, 1.3]], [1, [2.6, -432.8, 1.4], [-4.0, -430.6, 1.3]]],
      cast=[C('rival', 'walk', [-2.4, -436.4], to=[-2.4, -432.0]), C('mitsui', 'stand', [-6.6, -432.3, T], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 12 low on the rival laughing
 dict(group='avenue_day', lens=30, cam=[[0, [-0.4, -433.0, 0.85], [-2.5, -431.3, 1.75]], [1, [-0.7, -432.7, 0.85], [-2.5, -431.3, 1.8]]],
      cast=[C('rival', 'laugh', [-2.5, -431.4], face=WEST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 13 from the shop's doorway, the rival points at it
 dict(group='avenue_day', lens=26, cam=[[0, [-5.0, -433.8, 1.45], [-2.3, -431.2, 1.5]], [1, [-4.8, -433.5, 1.45], [-2.3, -431.2, 1.5]]],
      cast=[C('rival', 'point', [-2.3, -431.3], face=WEST)], keep_clear=[[-2.8, -431, 1.6]], cam_clear=0.8),
 # 14 but it gets weirder: push in on him thinking
 dict(group='avenue_day', lens=28, cam=[[0, [-3.9, -433.6, 1.35], [-6.6, -432.2, 1.45]], [1, [-4.9, -433.0, 1.4], [-6.6, -432.2, 1.5]]],
      cast=[C('mitsui', 'think', [-6.6, -432.2, T], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 15 stacks of oiled paper umbrellas arrive: his clerks carry them in past the camera
 dict(group='avenue_day', lens=22, cam=[[0, [-0.4, -436.9, 1.3], [-5.4, -433.8, 1.0]], [1, [-0.8, -436.1, 1.25], [-5.4, -433.8, 1.0]]],
      cast=[C('clerk', 'carry_h', [-0.6, -434.8], to=[-4.2, -434.5], hold='closed', tilt=25), C('clerk2', 'carry_h', [0.4, -436.0], to=[-3.4, -435.6], hold='closed', tilt=25, phase=7),
            C('mitsui', 'point', [-6.4, -433.9, T], face=EAST)],
      props=[dict(kind='umbrella_closed', at=[-5.2 - 0.12 * (i % 4), -435.4 + 0.2 * i, D], tilt=12 + (i % 3) * 4, face=[-1, 0.1 * (i % 3 - 1)]) for i in range(8)], keep_clear=[[-2.8, -431, 1.6]]),
 # 16 he brushes his shop's mark on every one
 dict(group='avenue_day', lens=28, cam=[[0, [-3.9, -431.0, 1.35], [-6.4, -431.7, 0.75]], [1, [-4.6, -431.2, 1.3], [-6.4, -431.7, 0.75]]],
      cast=[C('mitsui', 'give_h', [-6.9, -432.6, T], face=[1, 0.6])],
      props=[dict(kind='umbrella_open', at=[-6.0, -431.6, T], tilt=62, face=[1, 0.2]), dict(kind='umbrella_open', at=[-5.2, -430.4, D], tilt=55, face=[1, -0.3]),
             dict(kind='umbrella_open', at=[-7.3, -430.6, T], tilt=50, face=[1, 0])], keep_clear=[[-2.8, -431, 1.6]], cam_clear=0.8),
 # 17 huge, black: his mark fills the frame (camera square on to the mark of a tilted umbrella)
 dict(group='avenue_day', lens=30, cam=[[0, [-2.88, -430.6, 1.57], [-4.24, -430.6, 0.72]], [1, [-3.31, -430.6, 1.30], [-4.24, -430.6, 0.72]]],
      props=[dict(kind='umbrella_open', at=[-5.0, -430.6, D], tilt=58, face=[1, 0])], keep_clear=[[-2.8, -431, 1.6]], cam_clear=0.8),
 # 18 impossible to miss: a row of them along his shop front
 dict(group='avenue_day', lens=24, lens_to=21, cam=[[0, [-1.2, -432.2, 1.3], [-5.0, -432.2, 1.0]], [1, [3.0, -432.6, 2.0], [-5.0, -432.2, 1.0]]],
      props=[dict(kind='umbrella_open', at=[-4.2, -435.8 + 0.85 * i, 0.0 if i % 2 else D], tilt=50, face=[1, 0]) for i in range(8)],
      cast=[C('mitsui', 'stand', [-6.4, -432.2, T], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 19 then one afternoon the sky goes black (crane up from him to the clouds)
 dict(group='avenue_rain', lens=22, cam=[[0, [-1.6, -435.8, 1.0], [-4.9, -433.5, 1.7]], [0.3, [-1.6, -435.8, 1.0], [-4.9, -433.5, 1.9]], [1, [-0.4, -437.2, 1.9], [-4.0, -429.0, 5.5]]],
      cast=[C('mitsui', 'shock', [-4.9, -433.5, D], face=EAST), C('clerk', 'scared', [-5.7, -434.5, D], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 20 his clerks run into the street
 dict(group='avenue_rain', lens=22, cam=[[0, [2.2, -430.6, 0.7], [-4.5, -433.2, 0.9]], [1, [2.0, -431.0, 0.75], [-4.0, -433.0, 0.9]]],
      cast=[C('clerk', 'run_h', [-4.8, -433.4, D], to=[-1.2, -432.4, 0], hold='closed', tilt=30), C('clerk2', 'run_h', [-4.6, -431.2, D], to=[-0.8, -430.0, 0], hold='closed', tilt=30, phase=7)],
      keep_clear=[[-2.8, -431, 1.6]]),
 # 21 and hand them to anyone
 dict(group='avenue_rain', lens=28, cam=[[0, [1.9, -434.7, 1.3], [-0.9, -431.6, 1.2]], [1, [1.6, -434.0, 1.3], [-0.9, -431.6, 1.2]]],
      cast=[C('clerk', 'give_h', [-1.5, -432.0], hold='open', face='samurai'), C('samurai', 'stand', [-0.3, -431.3], face='clerk')], keep_clear=[[-2.8, -431, 1.6]]),
 # 22 a samurai
 dict(group='avenue_rain', lens=30, cam=[[0, [1.5, -432.8, 1.2], [-0.3, -431.3, 1.55]], [1, [1.2, -432.5, 1.25], [-0.3, -431.3, 1.6]]],
      cast=[C('samurai', 'hold_h', [-0.3, -431.3], hold='open')]),
 # 23 a fish seller
 dict(group='avenue_rain', lens=30, cam=[[0, [3.6, -438.8, 1.2], [1.6, -437.0, 1.5]], [1, [3.3, -438.5, 1.25], [1.6, -437.0, 1.5]]],
      cast=[C('fish', 'hold_h', [1.6, -437.0], hold='open')]),
 # 24 a kid who's never bought anything
 dict(group='avenue_rain', lens=26, cam=[[0, [1.9, -441.8, 0.6], [0.4, -440.2, 1.25]], [1, [1.6, -441.4, 0.65], [0.4, -440.2, 1.3]]],
      cast=[C('kid', 'cheer_h', [0.4, -440.2], hold='open', s=0.85)]),
 # 25 not one of them pays
 dict(group='avenue_rain', lens=24, cam=[[0, [0.4, -437.4, 1.4], [-3.6, -432.6, 1.3]], [1, [0.2, -436.6, 1.4], [-3.6, -432.6, 1.3]]], lens_to=22,
      cast=[C('mitsui', 'stand', [-5.0, -433.6, D], face=EAST), C('woman', 'walk_h', [-2.2, -431.4], to=[-0.2, -430.0], hold='open')], keep_clear=[[-2.8, -431, 1.6]]),
 # 26 and the umbrellas walk off in every direction (high over the avenue)
 dict(group='avenue_rain', lens=24, cam=[[0, [6.5, -449.0, 6.0], [-2.0, -431.0, 0.0]], [1, [6.5, -453.0, 8.5], [-2.0, -430.0, 0.0]]],
      cast=[C(n, 'walk_h', a, to=b, hold='open', phase=i * 5) for i, (n, a, b) in enumerate([
          ('w1', [-2.0, -433.0], [-1.2, -437.6]), ('w2', [-1.0, -431.0], [0.8, -426.8]), ('w3', [-1.6, -434.4], [1.8, -437.6]), ('w4', [0.0, -432.0], [2.4, -428.6]),
          ('w5', [-1.2, -435.4], [-2.0, -440.0]), ('man', [0.6, -433.4], [3.2, -436.0]), ('woman2', [-0.4, -429.8], [-1.4, -425.4])])], keep_clear=[[-2.8, -431, 1.6]]),
 # 27 the rival can't stop laughing (sheltering under the paper shop's eave)
 dict(group='avenue_rain', lens=26, cam=[[0, [1.3, -434.2, 1.1], [5.2, -436.8, 1.5]], [1, [1.7, -434.7, 1.1], [5.2, -436.8, 1.5]]],
      cast=[C('rival', 'laugh', [5.0, -436.3, D], face=WEST), C('rival2', 'laugh', [5.5, -437.5, D], face='rival')]),
 # 28 "He's giving his shop away!"
 dict(group='avenue_rain', lens=32, cam=[[0, [2.5, -437.5, 1.35], [5.0, -436.3, 1.7]], [1, [2.9, -437.3, 1.4], [5.0, -436.3, 1.75]]],
      cast=[C('rival', 'point', [5.0, -436.3, D], face=WEST)]),
 # 29 Well, he is.
 dict(group='avenue_rain', lens=32, cam=[[0, [-2.7, -434.6, 1.45], [-5.0, -433.6, 1.7]], [1, [-3.4, -434.2, 1.5], [-5.0, -433.6, 1.75]]],
      cast=[C('mitsui', 'stand', [-5.0, -433.6, D], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 30 every umbrella carries his mark down a different street
 dict(group='aerial_rain', lens=24, zscale=3, cam=[[0, [0.5, -478.0, 20.0], [0.5, -425.0, 0.0]], [1, [0.5, -470.0, 26.0], [0.5, -415.0, 0.0]]],
      cast=walkers(40, -470, -395, seed=3), cam_clear=4.0),
 # 31 like paper lanterns bobbing across the city
 dict(group='aerial_rain', lens=24, zscale=5, cam=[[0, [0.5, -470.0, 26.0], [0.5, -415.0, 0.0]], [1, [-12.0, -505.0, 58.0], [0.5, -400.0, 0.0]]],
      cast=walkers(40, -470, -395, seed=3), cam_clear=4.0),
 # 32 and every one has to come back
 dict(group='avenue_rain', lens=22, cam=[[0, [2.8, -428.4, 1.5], [-5.0, -432.6, 1.1]], [1, [2.4, -429.6, 1.5], [-5.0, -432.6, 1.1]]],
      cast=[C('w1', 'walk_h', [0.8, -429.6], to=[-3.4, -431.6], hold='open'), C('w5', 'walk_h', [1.6, -436.8], to=[-3.2, -433.8], hold='open', phase=8),
            C('man', 'walk_h', [-1.0, -438.4], to=[-3.6, -434.8], hold='open', phase=15), C('mitsui', 'bow', [-5.2, -433.6, D], face=EAST)], keep_clear=[[-2.8, -431, 1.6]]),
 # 33 straight to his counter
 dict(group='avenue_rain', lens=22, cam=[[0, [-5.6, -429.4, 1.3], [-6.0, -433.4, 1.0]], [1, [-5.8, -430.0, 1.3], [-6.0, -433.4, 1.0]]],
      cast=[C('woman2', 'give_h', [-5.3, -433.4, D], hold='closed', tilt=60, face='mitsui'), C('mitsui', 'talk', [-6.7, -433.1, T], face='woman2')], cam_clear=0.6),
 # 34 where the cloth is cheap and the price is fixed: a full shop
 dict(group='avenue_rain', lens=22, cam=[[0, [-1.5, -428.6, 1.6], [-6.2, -432.8, 1.0]], [1, [-2.2, -429.5, 1.6], [-6.2, -432.8, 1.0]]],
      cast=[C('mitsui', 'give_h', [-6.6, -432.0, T], face='woman'), C('woman', 'talk', [-5.4, -431.6, D], face='mitsui'), C('woman2', 'stand', [-5.2, -433.4, D], face=WEST),
            C('man', 'stand', [-4.9, -434.6, D], face=WEST), C('clerk', 'stand', [-7.2, -434.2, T], face=EAST)],
      props=[dict(kind='umbrella_closed', at=[-4.8, -429.6 + 0.18 * i, D], tilt=14, face=[-1, 0]) for i in range(6)], keep_clear=[[-2.8, -431, 1.6]]),
 # 35 so whenever it rains, Edo jokes
 dict(group='avenue_rain', lens=26, cam=[[0, [4.6, -448.6, 1.4], [1.6, -445.0, 1.4]], [1, [4.2, -447.8, 1.4], [1.6, -445.0, 1.4]]],
      cast=[C('w1', 'hold_h', [1.3, -445.0], hold='open', face='w3'), C('w3', 'laugh', [2.3, -445.7], face='w1'), C('w5', 'wave', [0.4, -446.6], face=EAST)]),
 # 36 that his street spreads across the whole city
 dict(group='aerial_rain', lens=24, zscale=4, cam=[[0, [0.5, -446.0, 8.0], [0.0, -428.0, 0.0]], [1, [0.5, -505.0, 46.0], [0.0, -400.0, 0.0]]],
      cast=walkers(40, -470, -395, seed=3), cam_clear=4.0),
]
assert len(shots) == len(ep['shots']), (len(shots), len(ep['shots']))
for i, s in enumerate(shots): s.update(id=i, start=round(st[i], 3), end=round(st[i + 1], 3))
film = dict(fps=24, cast_dir='/tmp/castspr', mark='/tmp/mark_echigoya.png',
            groups=dict(avenue_day=dict(mood='day', center=[0, -432], radius=150), avenue_rain=dict(mood='rain', center=[0, -432], radius=150),
                        night_fire=dict(mood='night', center=[0, 110], radius=260), aerial_day=dict(mood='day', center=[0, -430], radius=650, fog=[60, 500], step=2),
                        aerial_rain=dict(mood='rain', center=[0, -430], radius=650, fog=[60, 500], step=2)), shots=shots)
json.dump(film, open(out, 'w'), indent=1); print(len(shots), 'shots', round(st[-1], 2), 's')
cast = json.load(open(__file__.replace('umbrellas_shots.py', 'cast_umbrellas.json')))['cast']
missing = sorted({(c['who'], c['pose']) for s in shots for c in s.get('cast', []) if c['pose'] not in cast.get(c['who'], {}).get('poses', [])})
assert not missing, f'poses not drawn: {missing}'
