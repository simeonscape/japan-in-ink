"""Make the render job for an episode: python blender/film/job.py <episode dir> <out dir>

Writes <out>/film_job.json (+ film_spec.json and cast.json from kit.py when the episode has no film_job.json of its own),
with every path made absolute, so the render jobs only need the out dir."""
import json, os, subprocess, sys
ep_dir, out = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
own = os.path.join(ep_dir, 'film_job.json')
if os.path.exists(own):
    j = json.load(open(own))
    for k in ('spec', 'cast'):
        p = j[k] if os.path.isabs(j[k]) else os.path.abspath(j[k]); dst = os.path.join(out, os.path.basename(p))
        if p != dst: open(dst, 'w').write(open(p).read())
        j[k] = dst
else:
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, 'kit.py'), ep_dir, out], check=True)
    ep = json.load(open(os.path.join(ep_dir, 'episode.json')))
    j = dict(spec=os.path.join(out, 'film_spec.json'), cast=os.path.join(out, 'cast.json'),
             marks=[dict(text=ep.get('umbrella_mark', '') or ' ', out='/tmp/mark_film.png')], jobs=20, res=1080, samples=5, only='')
sample = os.path.basename(os.path.normpath(ep_dir)).startswith('sample-')
if sample and (json.load(open(os.path.join(ep_dir, 'episode.json'))).get('film_preview') or os.environ.get('FILM_PREVIEW') == 'true'): j['preview'] = True
if sample and json.load(open(os.path.join(ep_dir, 'episode.json'))).get('film_only'): j['only'] = json.load(open(os.path.join(ep_dir, 'episode.json')))['film_only']      # "3,7": film just these shots again (numbers from 0), the rest comes from the last run
if not sample: j.pop('preview', None); j['only'] = ''   # a dated episode always gets its whole video
json.dump(j, open(os.path.join(out, 'film_job.json'), 'w'), indent=1); print(json.dumps(j))
