"""My own estimate, made before reading the soil team's file: does the turning point get in?
need(s) = q x core area(s) x R - thread pull(s), s = length of drill in the soil, worst s from 1.5 to 20 mm. avail = push along the drill (tip_push.txt).
q  = cone pressure of the top 2 cm: c x Nc(phi) x 1.3 to 2 (shape, roots, small cone), bearing theory
R  = what is left of the push when the point turns: sand 1/(1+slip/1.34), fitted to ONE test (Geo-Congress 2023: 1 % left at slip 133), slip = rim speed / advance speed.
     loam and clay do not flow like sand: R 0.1 to 0.5, GUESSED
thread pull = part x (0.8 c + small weight) x cylinder round the thread; part 0.15 to 0.6 GUESSED (shallow, one sided)
advance needed: 61 mm in the 25 to 30 s the program gives = 2 mm/s, 60 turns a minute"""
import numpy as np, trimesh, json, math
m = trimesh.load('kedge/out38/drill_leg_L_auger.stl'); S = np.arange(1.5, 20.1, .5); core, thr = [], []
for s in S:
    d = m.section(plane_origin=(106.63-s, 0, 0), plane_normal=(1, 0, 0)).discrete; r = max((np.hypot(e[:, 1], e[:, 2]) for e in d), key=lambda q: q.max()); core.append(r.min()); thr.append(r.max())   # outer ring only, not the hole for the shaft
core, thr = np.array(core), np.array(thr); area = math.pi*core**2; cyl = np.cumsum(2*math.pi*thr*.5)
rng = np.random.default_rng(3); n = 20000; U = lambda a, b: rng.uniform(a, b, n); LU = lambda a, b: np.exp(rng.uniform(math.log(a), math.log(b), n))
soils = {'dug bed': (1, 3, 25, 31, (.1, .5)), 'settled loam': (3, 8, 27, 33, (.1, .5)), 'lawn': (8, 18, 28, 35, (.1, .5)), 'damp sand': (.5, 2, 32, 38, (.06, .3)), 'dry sand': (0, .3, 30, 38, None)}
AV = {'loose rope': (.17, .25), '1 N': (.3, .7), '3 N': (1.3, 1.8)}; slip = 2*math.pi*1.0*4.0/2.0
print('slip %.0f, sand formula leaves %.2f. core radius at 5/10/15 mm: %s mm' % (slip, 1/(1+slip/1.34), np.interp([5, 10, 15], S, core).round(1)))
out = {}
for k, (c0, c1, p0, p1, rr) in soils.items():
    c = U(c0, c1)*1e3; ph = np.radians(U(p0, p1)); Nq = np.exp(math.pi*np.tan(ph))*np.tan(math.pi/4+ph/2)**2; q = (c*(Nq-1)/np.tan(ph)*U(1.3, 2)+16e3*.004*Nq*1.5)*1e-6
    R = LU(*rr) if rr else U(.06, .2); part = U(.15, .6); tau = (.8*c+16e3*.004*np.tan(ph))*1e-6
    need = (q[:, None]*area[None]*R[:, None]-part[:, None]*tau[:, None]*cyl[None]); w = need.max(1); st = (q[:, None]*area[None]-0).max(1)
    out[k] = dict(q=np.percentile(q, (10, 50, 90)).round(2).tolist(), need=np.percentile(w, (10, 50, 90)).round(2).tolist(), share={a: round(float((U(*b) >= w).mean()*100)) for a, b in AV.items()})
    out[k]['if R 0.1'] = {a: round(float((U(*b) >= (q[:, None]*area*.1-part[:, None]*tau[:, None]*cyl).max(1)).mean()*100)) for a, b in AV.items()}; out[k]['if R 0.5'] = {a: round(float((U(*b) >= (q[:, None]*area*.5-part[:, None]*tau[:, None]*cyl).max(1)).mean()*100)) for a, b in AV.items()}
    print(k, out[k])
json.dump(out, open('docs/review/attack_dart/evidence/bite_own.json', 'w'), indent=1)
