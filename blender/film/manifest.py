"""Writes <film dir>/frames.json for the ink stage's "art": "film" mode: which frames of each shot were rendered.

    python blender/film/manifest.py <film dir> [fps]
"""
import sys, os, json
d = sys.argv[1]; fps = int(sys.argv[2]) if len(sys.argv) > 2 else 24
shots = {k: sorted(int(f[:4]) for f in os.listdir(os.path.join(d, k)) if f.endswith('.jpg')) for k in os.listdir(d) if os.path.isdir(os.path.join(d, k))}
json.dump({'fps': fps, 'shots': {k: v for k, v in sorted(shots.items(), key=lambda x: int(x[0])) if v}}, open(os.path.join(d, 'frames.json'), 'w'))
print({k: len(v) for k, v in shots.items()})
