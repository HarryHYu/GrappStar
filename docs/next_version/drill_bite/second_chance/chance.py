"""A second, independent number: in how many of 100 ordinary places does the black dart's drill get past 2 cm?   python chance.py -> chance.txt   CALCULATED, nothing tested.
Written before reading LEG_OUT_PROGRAM.md and HARD_GROUND. Own idea of the ground: every quantity is a share of the cone resistance q at 1 to 2 cm depth.
 against:  the drill's solid core must push soil aside: q * area of the core, less because it turns (rotating probes: half to three quarters less; published), less near the surface
 for:      the hand on the back (g along the drill) + what the thread holds: each turn of the thread leans on the soil above it, at most that soil's strength su = q / Nk
 the motor: turning rubs the drill's outside at a share of su; over the motor's torque it stops
A drill that is held up does not move on. A turning point that scrapes its way through is the case 'cuts': the core then needs only 0.1 to 0.4 of the push."""
import numpy as np, os, json; H = os.path.dirname(os.path.abspath(__file__)); N = 40000
s = np.arange(.25, 95.1, .25); core = np.interp(s, [0, .3, 14, 20, 40, 60, 95], [.3, .36, 3., 3.1, 3.75, 4.6, 4.8]); crest = np.maximum(core, np.interp(s, [0, 1.2, 2, 3, 4, 14, 95], [0, 0, 1.19, 2.01, 2.89, 6.5, 6.5])); PITCH = 12.   # mm, read off the drill's mesh (kedge/out39), s = along the drill from its point
GROUND = {"park or lawn, moist": (.9, .55), "park or lawn, dry spell": (2.0, .45), "ordinary, moist and dry mixed": (1.25, .70), "dug bed, settled by rain": (.35, .55), "freshly dug bed": (.15, .5)}   # MPa: middle, spread (log)
def draw(n, r, g):
    m, sp = GROUND[g]; q = m*np.exp(sp*r.standard_normal(n)); return dict(q=q, turn=r.uniform(.25, .6, n), nk=r.uniform(9, 18, n), cover=r.uniform(.5, 1.2, n), lean=r.uniform(26, 31, n), crumb=r.uniform(.3, 1., n), rub=r.uniform(.3, .7, n), stone=r.random(n) < .05)
def balance(d, k, push, part=1.):
    """N along the drill at depth s[k] : hand + thread - core (negative = held up)"""
    x = s[:k+1]; q = d["q"][:, None]*1.; z = x*np.sin(np.radians(d["lean"]))[:, None]; i = k; su = d["q"]/d["nk"]
    near = np.minimum(1, .35+.65*(z[:, i]/(6*2*core[i])))                      # a core close to the surface lifts the soil instead of squeezing it: 0.35 to 1 of q
    R = d["q"]*np.pi*core[i]**2*near*d["turn"]
    a = np.pi*(crest[:k+1]**2-core[:k+1]**2)/PITCH*.25            # thread face per 0.25 mm of drill; the soil above it along the drill reaches s[i]-x back to the surface
    Nc = np.minimum(9, 1.2*d["cover"][:, None]*(s[i]-x)[None, :]/(2*np.maximum(crest[:k+1], .5))[None, :]+1.)
    T = su*d["crumb"]*(a[None, :]*Nc).sum(1); return push+T-R, R, T
def torque(d, k): x = slice(0, k+1); return (d["q"]/d["nk"]*d["rub"])*(2*np.pi*crest[x]**2*.25).sum()/1000                                     # N m
def run(g, grams, motor=.13, n=N, seed=1, to=20., cuts=False, q=None, **fix):
    r = np.random.default_rng(seed); d = draw(n, r, g); d['q'] = d['q'] if q is None else (q if np.ndim(q) else np.full(n, q)); d['turn'] = r.uniform(.1, .4, n) if cuts else d['turn']; [d.__setitem__(k, np.full(n, v)) for k, v in fix.items()]; ok = ~d["stone"]; P = grams*.00981
    for t in np.arange(1., to+.01, 1.):
        k = int(round(t/.25))-1; b, _, _ = balance(d, k, P); ok &= b > 0; ok &= torque(d, k) < motor*.8
    return ok, d
if __name__ == "__main__":
    out = []; say = lambda t="": (print(t), out.append(t)); pct = lambda o: 100*o.mean()
    say("one drill, past 2 cm along the drill, in x of 100 places. 47 g = leg out, 26 g = program as it is, 87 g = leg out and 1 N of rope, 150 and 300 g = by hand")
    for g in GROUND: say(f"  {g:32s} middle {GROUND[g][0]:.2f} MPa  "+"  ".join(f"{G} g: {pct(run(g, G)[0]):3.0f}" for G in (26, 47, 87, 150, 300))+f"  | all the way in (9 cm), 47 g: {pct(run(g, 47, to=90.)[0]):.1f}")
    G0 = "ordinary, moist and dry mixed"
    def both(G, **k): a, d = run(G0, G, seed=1, **k); b, _ = run(G0, G, seed=2, q=d["q"], **k); return pct(a & b)
    say("\nordinary ground, " + "; ".join(f"{G} g: one drill {pct(run(G0, G)[0]):.0f}, both {both(G):.0f}, if the turning point cuts {pct(run(G0, G, cuts=True)[0]):.0f} and {both(G, cuts=True):.0f}" for G in (26, 47)))
    G0 = "ordinary, moist and dry mixed"; say("\nwhat moves it, ordinary ground, 47 g: each input at its 10 % and its 90 % value, the others as drawn")
    q10, q90 = [GROUND[G0][0]*np.exp(z*GROUND[G0][1]) for z in (-1.28, 1.28)]
    for nm, a, b in (("q", q10, q90), ("turn", .285, .565), ("nk", 9.9, 17.1), ("cover", .57, 1.13), ("crumb", .37, .93), ("lean", 26.5, 30.5), ("rub", .34, .66)): say(f"  {nm:6s} {a:5.2f}: {pct(run(G0, 47, **{nm: a})[0]):3.0f}    {b:5.2f}: {pct(run(G0, 47, **{nm: b})[0]):3.0f}")
    say(f"  push 26 g: {pct(run(G0, 26)[0]):.0f}, 94 g: {pct(run(G0, 94)[0]):.0f};  motor 0.065 N m: {pct(run(G0, 47, motor=.065)[0]):.0f}, 0.26: {pct(run(G0, 47, motor=.26)[0]):.0f}")
    r = np.random.default_rng(1); d = draw(8, r, G0); d = {k: np.full(1, v) for k, v in dict(q=1.25, turn=.42, nk=13.5, cover=.85, lean=29., crumb=.65, rub=.5).items()}
    say("\none middle place, 1.25 MPa, N along the drill (push 0.46): "+"; ".join(f"{t:.0f} mm: core {R[0]:.2f}, thread {T[0]:.2f}, torque {torque(d, k)[0]:.3f} N m" for t in (2, 5, 10, 15, 20, 40, 90) for k in [int(t/.25)-1] for _, R, T in [balance(d, k, 0)]))
    open(H+"/chance.txt", "w").write("\n".join(out)+"\n")
