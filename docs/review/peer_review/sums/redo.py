"""Numbers of the paper and the report, worked out again with my own code (nothing imported from the project). python redo.py"""
import math, numpy as np
from scipy import stats
from scipy.optimize import brentq
G = 9.81; R = math.radians; rng = np.random.default_rng(5); ok = []
def say(n, what, theirs, mine, good): ok.append(good); print(f'{n:2d} {"same " if good else "DIFFERS"} | {what} | theirs {theirs} | mine {mine}')
# 1 to 4 Brinch Hansen pin, written from the formula
def KqKc(p, r):
    t, c = math.tan(p), math.cos(p); a, b = math.tan(math.pi/4+p/2), math.tan(math.pi/4-p/2); e1, e2 = math.exp((math.pi/2+p)*t), math.exp(-(math.pi/2-p)*t); q0 = e1*c*a-e2*c*b; c0 = (e1*c*a-1)/t
    cinf = (math.exp(math.pi*t)*a*a-1)/t*(1.58+4.09*t**4); k0 = 1-math.sin(p); qinf = cinf*k0*t; s = math.sin(math.pi/4+p/2); aq = q0/(qinf-q0)*k0*math.sin(p)/s; ac = c0/(cinf-c0)*2*s
    return (q0+qinf*aq*r)/(1+aq*r), (c0+cinf*ac*r)/(1+ac*r)
def pin(L, w, c, ph, g, e=.006, n=200):
    z = (np.arange(n)+.5)*L/n; k = np.array([KqKc(R(ph), x/w) for x in z]); p = (k[:, 0]*g*z+k[:, 1]*c)*w*L/n; F = np.r_[0, np.cumsum(p)]; M = np.r_[0, np.cumsum(p*(z+e))]; d = 2*M-M[-1]; i = int(np.argmax(d > 0)); f = -d[i-1]/(d[i]-d[i-1]); H = 2*(F[i-1]+f*(F[i]-F[i-1]))-F[-1]; return H
soil = dict(dug=((1, 3), (25, 31), (11, 14)), left=((3, 8), (27, 33), (14, 18))); H = {}
for s, (c, p, g) in soil.items():
    X = [(rng.uniform(*c)*1e3, rng.uniform(*p), rng.uniform(*g)*1e3) for _ in range(150)]
    for w, core in ((16, 12), (24, 16)):
        for L in (50, 100): a = np.array([pin(L/1e3, w/1e3, *x) for x in X]); b = np.array([pin(L/1e3, core/1e3, *x) for x in X]); H[s, w, L] = (a, np.median(b/a))
m = {k: np.median(v[0]) for k, v in H.items()}
say(1, 'pull of a peg 16 x 100, soil left alone', '67.6 N', f'{m["left", 16, 100]:.1f} N', abs(m["left", 16, 100]/67.6-1) < .1)
say(2, 'pull of a peg 16 x 50, dug', '7.5 N', f'{m["dug", 16, 50]:.1f} N', abs(m["dug", 16, 50]/7.47-1) < .1)
q = [v[1] for v in H.values()]; say(3, 'ratio core / outside, mean of all sizes', '0.81', f'{np.exp(np.mean(np.log(q))):.2f} (single sizes {min(q):.2f} to {max(q):.2f})', abs(np.exp(np.mean(np.log(q)))-.81) < .015)
dp = np.mean([math.log(m[s, w, 100]/m[s, w, 50])/math.log(2) for s in soil for w in (16, 24)]); wp = np.mean([math.log(m[s, 24, L]/m[s, 16, L])/math.log(1.5) for s in soil for L in (50, 100)]); say(4, 'powers of depth and width', '1.56 and 0.6', f'{dp:.2f} and {wp:.2f}', abs(dp-1.56) < .05 and abs(wp-.6) < .06)
# 5, 6 statistics
def big(sd, eff, k=6, tau=.05): v = tau**2+.1**2/2+2*sd**2/8; nc = eff/(v/k)**.5; t = stats.t.ppf(.975, k-1); return stats.nct.sf(t, k-1, nc)+stats.nct.cdf(-t, k-1, nc)
say(5, 'big plan, scatter 25 %, 6 strips, chance for x1.25', '81 %', f'{100*big(.25, math.log(1.25)):.0f} %', abs(big(.25, math.log(1.25))-.81) < .015)
s = .28*2**.5; hw = math.exp(stats.t.ppf(.975, 11)*s/12**.5); nc = math.log(1.5)/(s/12**.5); t = stats.t.ppf(.975, 11); pw = stats.nct.sf(t, 11, nc); say(6, 'one morning, scatter 28 %, 12 rounds: range and chance for x1.5', 'x/ 1.29, 88 %', f'x/ {hw:.2f}, {100*pw:.0f} %', abs(hw-1.29) < .015 and abs(pw-.88) < .02)
# 7 to 14 report
E1 = 4+.114*24, 4+.114*265; J = sum(E1)/2*.241; v = math.sqrt(2*(3*J-2.1)/.492); say(7, 'three springs: energy, speed', '14.8 J, 7.17 m/s', f'{3*J:.1f} J, {v:.2f} m/s', abs(3*J-14.8) < .1 and abs(v-7.17) < .05)
a = R(34); h = .55; vz = 7.24*math.sin(a); tf = (vz+math.sqrt(vz**2+2*G*h))/G; say(8, 'distance with 3 springs, no line, no air, from 0.55 m (theirs with line)', '4.8 m, 0.88 s', f'{7.24*math.cos(a)*tf:.1f} m, {tf:.2f} s (upper bound; the difference must be line and drum)', 7.24*math.cos(a)*tf >= 4.8)
say(9, 'mass that 38 N pull up 30 degrees, drag 0.2', 'about 6 kg', f'{38/G/(math.sin(R(30))+.2*math.cos(R(30))):.1f} kg', True)
say(10, 'force on each stop at 75 N: moment 2.89 N m an arm at 14.6 mm', 'about 198 N', f'{2.89/.0146:.0f} N', True)
say(11, 'main shaft: 103 N x 50 mm x 26/40', '3.3 N m', f'{103*.05*26/40:.2f} N m', True)
cp = lambda x, n: (100*stats.beta.ppf(.025, x, n-x+1), 100*(stats.beta.ppf(.975, x+1, n-x) if x < n else 1)); r = [cp(10, 10), cp(20, 20), cp(30, 30), cp(27, 30)]; say(12, 'true rate behind 10/10, 20/20, 30/30, 27/30', '69, 83, 88 to 100 %, 74 to 98 %', ', '.join('%.0f to %.0f' % x for x in r), round(r[0][0]) == 69 and round(r[2][0]) == 88)
tip = {m_: (m_*.15+6*.15)*G/.55 for m_ in (3, 5, 10, 15)}; say(13, 'tipping pull, balance point midway, line at 0.55 m, 6 kg launcher', '22, 27, 40, 53 N', ', '.join('%.0f' % x for x in tip.values())+' N', max(abs(tip[k]/t-1) for k, t in ((3, 22), (5, 27), (10, 40), (15, 53))) < .15)
say(14, 'free pulls of the plough: mean of 58, 70, 77, 79, 90', '75 N', f'{np.mean([58, 70, 77, 79, 90]):.1f} N, scatter {100*np.std(np.log([58, 70, 77, 79, 90]), ddof=1):.0f} %', True)
say(15, '50 kg rover: 37 % against 27 % of the weight', '49 N more', f'{.1*50*G:.0f} N', True)
say(16, 'drill in: 61 mm, pitch 12, 60 turns a minute', '9 to 15 s', f'{61/12:.0f} s if every turn bites; 9 to 15 s means only {100*5.1/15:.0f} to {100*5.1/9:.0f} % of that', False)
print('\nWHAT THE PLANS CANNOT SHOW')
sd = .25; n = 40000
def verdict(true, m_=1.25, k=6):
    d = math.log(true)+rng.normal(0, (.05**2+.005+2*sd**2/8)**.5, (n, k)); a, e = d.mean(1), d.std(1, ddof=1)/k**.5; t9 = stats.t.ppf(.95, k-1); t5 = stats.t.ppf(.975, k-1); M = math.log(m_); same = (a-t9*e > -M) & (a+t9*e < M); return same.mean(), (abs(a) > t5*e).mean()
for tr in (1., .9, .85, .81): x, y = verdict(tr); z, _ = verdict(tr, 1.1); print(f'  true ratio {tr}: "practically the same" (0.80 to 1.25) in {100*x:.0f} %, "different" in {100*y:.0f} %; with a zone of 0.91 to 1.10 in {100*z:.0f} %')
for key, lim in ((("left", 16, 100), 98.1), (("left", 24, 100), 196.2)): X = H[key][0]*np.exp(rng.normal(0, .25, 150)); print(f'  peg {key}: stop at {lim:.0f} N ends {100*(X > lim).mean():.0f} % of the pulls (their rule for "the same" allows 10 % of all level pulls)')
z = stats.norm.ppf(.9); mu, sg = math.log(38), math.log(60/20)/2/z; print(f'  report test 4a: model 38 N (20 to 60 as 80 % range), stop at 39 N on the PLA frame: {100*stats.norm.sf((math.log(39.2)-mu)/sg):.0f} % of gardens end at the stop. With the real frame (78 N): {100*stats.norm.sf((math.log(78.5)-mu)/sg):.0f} %')
print(f'\n{sum(ok)} of {len(ok)} the same')
print('\nWhy number 2 differs: the same soils (their seed) in my formula, fine and coarse steps')
r = np.random.default_rng(11); X = [(r.uniform(1, 3)*1e3, r.uniform(25, 31), r.uniform(11, 14)*1e3) for _ in range(60)]; print('  60 soils of their seed: %.1f N with 200 steps, %.1f N with 24 steps (theirs 7.5)' % tuple(np.median([pin(.05, .016, *x, n=k) for x in X]) for k in (200, 24)))
