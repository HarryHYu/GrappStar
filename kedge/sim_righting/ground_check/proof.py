"""python3 proof.py RUNS   how well would an extra proof after drilling work? Counts the runs of program 4.8 that were accepted as upright.
Doubt = the arms end short of their stops (under 47 of 49.75 degrees) or the dart turned by more than LIMIT degrees while it drilled."""
import glob, json, os, re, sys
R = []
for f in glob.glob(sys.argv[1] + '/*.jsonl'):
    m = re.match(r'(v48|noisy)_(rough|slope_loam|thrown_loam)', os.path.basename(f))
    for r in map(json.loads, open(f)) if m else []:
        if r['why'] == 'upright' and 'turn' in r: r['good'] = min(r['depth']) >= 25 and r['endTiltG'] < 35 and not r['stone']; R.append((m[1], 'rough' if m[2] == 'rough' else 'smooth', r))
for v in ('v48', 'noisy'):
    for g in ('rough', 'smooth'):
        L = [r for a, b, r in R if (a, b) == (v, g)]; bad = [r for r in L if not r['good']]; ok = [r for r in L if r['good']]
        for lim in (10, 15, 20, 999) if L else ():
            f = lambda r: r['podEnd'] < 47 or r['turn'] > lim
            print(f"{'4.8' if v == 'v48' else '4.8, shaking sensor':20s} {g:6s} limit {lim if lim < 999 else 'none':>4}: bad found {sum(map(f, bad))} of {len(bad)}, good doubted {sum(map(f, ok))} of {len(ok)}")
