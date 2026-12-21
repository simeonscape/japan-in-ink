"""Split a film spec into balanced render jobs for the GitHub matrix (film.yml).

    python blender/film/plan.py film.json [--jobs 20] [--step 1]  ->  prints a JSON list [{"k": 0, "only": "3,4,9", "est": 412}, ...]

Each job renders some shots with film.py --only. A job pays a setup cost for every mood group it touches (open the
town and trim it to the group), so the planner keeps a group's shots together where it can and balances the rest by
estimated seconds (longest shots first onto the least loaded job)."""
import json, math, sys

SEC = {'street': 7.5, 'aerial': 16.0}   # seconds per rendered frame at 1080x1920, 5 samples, 4 cores (measured 12-16)
SETUP = 150                              # open the town + trim + cast cards for one group


def plan(spec, jobs=20, step=1):
    fps = spec.get('fps', 24); groups = spec['groups']; items = []
    for s in spec['shots']:
        g = groups[s['group']]; st = int(g.get('step', step)); nf = max(1, round((s['end'] - s['start']) * fps))
        n = len(set(range(1, nf + 1, st)) | {nf}); kind = 'aerial' if g.get('radius', 150) > 400 else 'street'
        items.append((n * SEC[kind], s['id'], s['group']))
    items.sort(reverse=True)
    jobs = max(1, min(jobs, len(items)))
    load = [0.0] * jobs; shots = [[] for _ in range(jobs)]; gs = [set() for _ in range(jobs)]
    for cost, sid, grp in items:
        k = min(range(jobs), key=lambda j: load[j] + cost + (0 if grp in gs[j] else SETUP))
        load[k] += cost + (0 if grp in gs[k] else SETUP); shots[k].append(sid); gs[k].add(grp)
    return [{'k': k, 'only': ','.join(str(i) for i in sorted(shots[k])), 'est': round(load[k])} for k in range(jobs) if shots[k]]


if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    spec = json.load(open(a[0]))
    out = plan(spec, int(opt('--jobs', 20)), int(opt('--step', 1)))
    if '--human' in a:
        for j in out: print(j['k'], j['est'], 's', j['only'], file=sys.stderr)
    print(json.dumps(out))
