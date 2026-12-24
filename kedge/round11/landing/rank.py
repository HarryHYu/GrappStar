"""Which black part goes first in a landing?   python rank.py -> rank.txt    needs ground.json, frame_fe_0.8.json, frame_fe_0.65.json, ../leg_long/runs. CALCULATED, nothing tested"""
import json, math, numpy as np, ground as g, flank as fl; H = g.H; o = []; say = lambda t="": (print(t), o.append(t)); GR = json.load(open(H+"/ground.json")); A, B = (json.load(open(H+f"/frame_fe_{x}.json")) for x in ("0.8", "0.65"))
def per(k):      # MPa between the layers for 100 N: low = value of the whole part (0.1 % left out), high = the worst corner; mean of the two grids
    return np.array([np.mean([x[k]["layers_pull"] for x in (A, B)]), np.mean([max(s[0] for s in x[k]["spots"]) for x in (A, B)])])
nose = per("nose_along")+.15*per("nose_up"); tail = per("tail_along")+.15*per("tail_up"); cap, dr, be, ba = per("flank_cap"), per("flank_drill_trays"), per("belly"), per("back")
say("FRAME, MPa between the layers for each 100 N from the ground (whole part to worst corner): "+", ".join(f"{n} {a[0]:.1f} to {a[1]:.1f}" for n, a in (("nose", nose), ("tail", tail), ("flank on the hinge cap", cap), ("flank, drill leaning on the side wall", dr), ("belly", be), ("back", ba))))
say("nose and tail with 15 % of the force sideways. The hardness is that of a thin probe, a long flat side feels less, perhaps a third (cohesion 2 to 20 kPa x 6 + the soil's own weight in the way): so a range\n")
HM = {w: g.hmap(w) for w in g.WAY}; NP = np.array([n for n, _ in g.P])
def one(w, q, v):      # one hardness -> [whole part, worst corner] MPa, force, mm
    h = HM[w]; d, N = g.stop(h, q, v)
    if w != "flank": return N*{"nose": nose, "tail": tail, "belly": be, "back": ba}[w]/100, N, d
    p = NP[h["part"][h["d"] < d]]; D = np.mean([x.startswith("drill") for x in p]); C = np.mean([x.startswith("cap") for x in p]); f = min(1., max(fl.fall(h, q, v, x, T=.03)["g"] for x in (-20, 0, 20))*g.M*g.G/N); return N*f*(D*dr+C*cap)/100, N*f, d
def frame(w, s, v):    # flat sides: from a third of the probe's hardness to all of it
    a = one(w, g.SOIL[s], v); b = a if w == "nose" else one(w, g.SOIL[s]/3, v); return (b[0][0], a[0][1]), (b[1], a[1]), (b[2], a[2])
def mark(m): x = math.sqrt(m[0]*m[1]); return "ok" if m[1] < 12 else "bad layers: perhaps" if x < 12 else "bad layers: probably" if x < 30 else "good layers too: probably"
say("THE FRAME.  speed into the ground: 1.5 = topples over, 3.1 = fall from 0.5 m, 4.4 = 1 m, 5 = throw of 7 m/s at 45 degrees, 6.5 = steep throw, 8 = the most. Flat sides: low end = a third of the hardness, whole part; high end = all of it, worst corner. Then: does it crack?")
for w in ("nose", "tail", "belly", "back", "flank"):
    for s in ("dug bed", "moist lawn", "settled soil"):
        for v in (1.5, 3.1, 4.4, 5.0, 6.5, 8.):
            m, F, d = frame(w, s, v); say(f"  {w:6s}{s:13s}{v:4.1f} m/s  {F[0]:5.0f} to {F[1]:5.0f} N  {F[0]/g.M/g.G:4.0f} to {F[1]/g.M/g.G:4.0f} g  stops in {d[1]:3.0f} to {d[0]:3.0f} mm  {m[0]:5.1f} to {m[1]:5.1f} MPa  {mark(m)}")
say("\nTHE DRILL, solid part behind the motor (9.6 mm thick, steel shaft inside carries a fifth), flank first, dart free to turn. 12 MPa at 1260 N mm, 30 at 3150")
g.NECK = 88.; fl.MB, fl.XB = .005, 112.; h = g.hmap("flank")
for s in ("dug bed", "moist lawn"): say(f"  {s:13s}"+" | ".join(f"{v} m/s: {b*.8/84:4.0f} MPa ({b:.0f} N mm)" for v in (3.1, 4.4, 5.) for b in [max(fl.fall(h, g.SOIL[s], v, t)["bend"] for t in (-20, 0, 20))])+"   (less if it touches the side wall first)")
M = [x["ff"][p]["M"] for f in ("arch", "bar") for s in ("loam", "sand") for x in json.load(open(H+f"/../leg_long/runs/land_{f}_{s}.json"))["res"] for p in ("landing",) if p in x["ff"]]; F2 = [max(x["ff"].get(p, {"M": 0})["M"] for p in ("flight", "landing")) for f in ("arch", "bar") for s in ("loam", "sand") for x in json.load(open(H+f"/../leg_long/runs/land_{f}_{s}.json"))["res"]]
say(f"\nTHE LEG'S RING when the dart tumbles at 6.8 m/s ({len(F2)} simulated landings on hard flat ground, so rather too high): turning force at the leg, both sides")
for p in (50, 75, 90, 95): m = np.percentile(F2, p); say(f"  in {100-p:2d} of 100 landings more than {m:.2f} N m: ring {min(.7*m, .38)*13.9/.305:4.1f} MPa (70 % on one side; the small piece lets go at 0.38 N m)")
say(f"  over 12 MPa in {100*np.mean(np.array(F2)*.7*13.9/.305 > 12):.0f} of 100")
say("\nARMS (from docs/review/attack_dart, not done again): normal throw 0.3 N m a side (0.1 to 0.9), flat landing 1.4 to 2.4; the thick round shaft slips on its motor at 0.47 to 0.98")
for t in (.3, .98): s = 8.7*t/1.25; say(f"  round shaft at {t} N m: {s:.1f} MPa of shear partly between the layers, bad layers take about {.6*12:.0f}")
say("\nROPE POST: feels nothing of the landing itself, only a rope that goes tight in flight (150 to 450 N, limit 124 N at 20 MPa, 74 N at 12: docs/review/attack_dart11)")
say("\nSTONE. Nose first: the soft nose (5.4 cm3, 20 mm long, E 26 MPa) is squeezed: k about 350 N/mm")
for v in (3.1, 4.4, 5., 6.5, 8.): F = v*math.sqrt(350e3*g.M); m = F*nose/100; say(f"  {v} m/s: {F:5.0f} N, {F/g.M/g.G:4.0f} g, nose squeezed {F/350:.1f} mm, frame {m[0]:.0f} to {m[1]:.0f} MPa  {mark(m)}")
for k in (300e3, 3000e3): say(f"  flank or tail, no soft part between, stiffness {k/1e6:.1f} kN/mm (GUESSED): "+", ".join(f"{v} m/s {v*math.sqrt(k*g.M):.0f} N" for v in (3.1, 5., 6.5)))
say("\nTHE PLASTIC DART (PLA, no wires, no cells: about 170 g; layers 15 MPa careful, one study measured 5 for standing prints), dug bed"); g.M = .17
for v in (3.1, 4.4):
    for w in ("nose", "flank"): m, F, d = frame(w, "dug bed", v); say(f"  {v} m/s {w:6s}{F[0]:4.0f} to {F[1]:4.0f} N  {m[0]:.1f} to {m[1]:.1f} MPa")
open(H+"/rank.txt", "w").write("\n".join(o)+"\n")
