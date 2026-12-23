"""Plan B: the light launcher with the steel pull springs, against the rubber one.  python planb.py
Spring law from the maker's list (docs/review/second_sums.md): 4.0 N + 0.114 N/mm, 165 mm long, 53 g, limit 38.4 N. Not weighed yet."""
import json, math, os
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import sums as S
from params import *
F0, K, PRE, FREE, MS = 4.0, .114, 23.8, 165.0, 53.0
one = lambda x: F0+K*(PRE+x)                                   # one spring, x mm drawn
energy = lambda n, s: n*((F0+K*PRE)*s+K*s*s/2)/1000
def run(n, stroke, sled, eta=.95, m_a=.25, gl=1.0):
    m = m_a+sled+n*MS/3e3+S.m_drum+S.m_line_kg_m*4.5; th = math.radians(UP_DEG); x = v = 0; dt = 2e-5
    while x < stroke/1000:
        F = eta*gl*n*one(stroke-x*1000)-S.DRAG-(m_a+sled)*G*(math.sin(th)+MU_SLIDE*math.cos(th)); v += F/m*dt; x += v*dt
    return v
def draw_for(n, limit):                                        # longest draw with a peak force under the limit
    return min(240.9, (limit/n-F0)/K-PRE)
short = S.T_SHORT*.95/R_FULL*1000-5-.25*G                      # what the small motor may pull on the sled, N
print(f"small motor may stretch with {short:.0f} N at most (gearbox, short time)")
base_len = MUZ_X1
rows = [("rubber", STRANDS, STROKE, S.stored(), S.band_force(STROKE), S.v1, S.M, base_len, S.m_sled*1000)]
for name, n, s in (("2 steel", 2, 240.9), ("3 steel, short draw", 3, draw_for(3, short)), ("3 steel, full draw", 3, 240.9)):
    sled = (21+3*n)/1000                                       # stronger sled, guessed
    length = base_len-BAND_HOME-STROKE+(FREE+PRE)+s
    M = S.M-S.m_band+n*MS+2*(length-base_len)*.045+3*n+8       # 8 g: stronger hook, pins and front
    rows.append((name, n, s, energy(n, s), n*one(s), run(n, s, sled), M, length, sled*1000))
print(f"{'':21s} stored  pull  motor%  speed  anchor  lands   mass  barrel  sled hits with")
out = []
for name, n, s, E, F, v, M, L, sl in rows:
    T = (F+5+.25*G)*R_FULL/1000/.95; R = S.flight(.25, v)[0]
    mv = sl/1000+(n*MS/3e3 if name != "rubber" else S.m_band/3e3); hit = .5*mv*v*v
    lo = hi = None
    if name != "rubber": lo, hi = (S.flight(.25, run(n, s, sl/1000, e, .25, g))[0] for e, g in ((.90, .9), (.98, 1.1)))
    else: lo, hi = S.lo, S.hi
    out.append(dict(name=name, draw=s, E=E, F=F, motor=T/S.T_SHORT, v=v, J=.125*v*v, R=R, lo=lo, hi=hi, M=M, L=L, hit=hit))
    print(f"{name:21s} {E:5.1f} J {F:4.0f} N  {T/S.T_SHORT*100:4.0f} %  {v:4.1f}  {.125*v*v:4.1f} J  {R:.1f} m ({lo:.1f} to {hi:.1f})  {M:4.0f} g  {L/10:.0f} cm  {hit:.1f} J  draw {s:.0f} mm")
nv = lambda n, s: math.sqrt(2*energy(n, s)*1.1/(.25+.027)); print("worst case without line, no losses, springs 10 % stronger:", [(r[0], round(S.flight(.25, nv(r[1], r[2]), False)[0], 1), round(nv(r[1], r[2]), 1)) for r in rows[1:]])
json.dump(out, open("planb.json", "w"), indent=1)
