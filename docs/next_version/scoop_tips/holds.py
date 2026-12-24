"""How often does it hold: thrown, and laid down by hand?   python holds.py > holds.txt, holds.json   100 of each, three sands, landing as "tumbling" in thrown.py.
Stricter than thrown.py: holds = the nose is under (more than a third of the blade) AND the line carries at least half of what the same scoop without extras carries in the middle when laid straight.
Before, a scoop that only slid could count in a sand where the straight one slides too.  laid = by hand, up to 5 degrees off straight.  Then 50 cm of pulling."""
import thrown, json; from thrown import *
SH = {"104 g": (.70, {}), "104 g + 75 g of coins on the blade": (.70, dict(extra=((75., (65., 0, 4.)),))), "104 g as a flat V + 75 g at the nose": (.70, dict(vee=K(20), nose_g=81.)),
      "140 g": (.8125, {}), "140 g + 120 g of coins on the blade": (.8125, dict(extra=((120., (75., 0, 5.)),))), "140 g as a flat V + 40 g at the nose": (.8125, dict(vee=K(20), nose_g=50.)), "140 g as a flat V + 100 g at the nose": (.8125, dict(vee=K(20), nose_g=110.))}
def make(nm):
    s, d = SH[nm]; q = {**E, "keelx": 1.5 if s < .8 else 1., **d}; ex = q.pop("extra", ()); b = body(SC.par(s, **q), extra=ex); b["L"] = SC.par(s)["L"]/1e3; return b
thrown.make = make; SAND = ("stirred", "skin x0.4", "skin x1.0")
def one(a):
    nm, k, kind = a; base = nm[:5].strip()
    for n_ in (nm, base):
        if n_ not in B_: B_[n_] = make(n_)
    B_["as it is"] = B_[base]; b = B_[nm]; so, cut, st, mu = sand(k, kind); REF.clear(); r = thrown.job((nm, k, kind, "tumbling")); ref = REF[k, kind]; roll = np.random.default_rng(k).uniform(-5, 5)
    l, _, _ = go(b, so, roll, k=st, cut=cut, mu=mu, way=.5); return r[0]*ref, r[2]/b["L"], l[-25:, 1].mean(), l[-25:, 3].mean()/b["L"], ref
if __name__ == "__main__":
    J = {}
    with Pool(4) as p:
        for nm in SH:
            J[nm] = dict(grams=make(nm)["M"]*1e3); print(f"{nm}: weighs {J[nm]['grams']:.0f} g", flush=True)
            for kind in SAND:
                r = np.array(p.map(one, [(nm, k, kind) for k in range(N)], chunksize=5)); half = .5*np.median(REFS[nm[:5], kind]) if (REFS := globals().setdefault("REFS_", {})).get((nm[:5], kind)) is not None else .5*np.median(r[:, 4]); REFS[nm[:5], kind] = r[:, 4]
                t = np.mean((r[:, 0] >= half) & (r[:, 1] > 1/3)); h = np.mean((r[:, 2] >= half) & (r[:, 3] > 1/3)); J[nm][kind] = dict(thrown=round(100*t), laid=round(100*h)); print(f"   {kind:10s} thrown {100*t:3.0f}, laid by hand {100*h:3.0f} of 100 | middle hold of those that hold, against laid straight: thrown {np.median(r[(r[:,0]>=half)&(r[:,1]>1/3),0])/half/2 if t else 0:.2f}, laid {np.median(r[(r[:,2]>=half)&(r[:,3]>1/3),2])/half/2 if h else 0:.2f} | straight one: middle {2*half:.0f} N of this sum", flush=True)
    json.dump(J, open(H+"/holds.json", "w"), indent=1)
