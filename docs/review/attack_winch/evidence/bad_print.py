"""Which joint of the hand winch jams first? The inner part is grown sideways by d on every side (the same as a hole that is 2 d too small) until it overlaps. The hand may shift and turn it a little."""
from wlib import *
def grow(s, d, dz=.25):
    b = s.bounding_box(); out = []
    for i in range(int(np.ceil((b[5]-b[2])/dz))):
        c = s.slice(b[2]+(i+.5)*dz); c = c.offset(float(d), m3.JoinType.Round) if d else c
        if not c.is_empty(): out.append(c.extrude(dz*1.0005).translate((0, 0, b[2]+i*dz)))
    return m3.Manifold.batch_boolean(out, m3.OpType.Add)
def cutz(s, a, b): return s ^ m3.Manifold.cube((400, 400, b-a)).translate((-200, -200, a))
fr, sh, dr, pl, ci, ck = (S[k] for k in ("frame", "shaft", "drum", "plate", "cin", "crank"))
ck = min((Rz(ck, a) for a in (-5, 5)), key=lambda s: ov(s, grow(cutz(sh, 21, 31), .2, 1.)))      # its flats exactly along the shaft's
J = {"collar on the coarse screw": (cutz(sh, 99, 113), ci, "turn"), "shaft in the drum": (cutz(sh, 117, 145), dr, ""), "shaft in the round plate": (cutz(sh, 156, 163.5), pl, ""), "shaft in the wall at the crank": (cutz(sh, 49.5, 54.5), fr, ""), "shaft in the middle wall": (cutz(sh, 85.5, 90.8), fr, ""),
     "round plate's ring in the frame": (cutz(pl, 155.6, 161.4) , fr, ""), "peg of the round plate": (cutz(pl, 158.6, 161.2) - m3.Manifold.cylinder(300, 19.5, 19.5, 96), fr, ""), "crank on the six sides": (cutz(sh, 21, 31), ck, "turn"), "shaft's collar through the round opening": (cutz(sh, 147, 150).translate((0, 0, 10)), fr, "")}
sh_ = [(0, 0)]+[(r*math.cos(t), r*math.sin(t)) for r in (.05, .1, .2) for t in np.arange(0, 6.2, .785)]
def job(k):
    inn, out, t = J[k]
    def bad(d):
        g = grow(inn, d, .25 if "screw" in k else .6); return min(ov(Rz(g, a).translate((x, y, 0)), out) for a in (np.arange(-2, 2.1, 1) if t else (0,)) for x, y in sh_[:1 if t else 9])
    v = {d: bad(d) for d in (.05, .1, .15, .19, .24, .29, .39)}; room = max([d for d in v if all(v[e] < .8 for e in v if e <= d)] or [0]); say = lambda d: "goes in" if v[d] < .8 else f"JAMS ({v[d]:.0f} mm3)"
    return f"{k:42s} {room:.2f}  | {say(.15):18s} | {say(.24)}"
if __name__ == "__main__":
    import multiprocessing as mp
    print(f"{'joint':42s} room on each side, mm (last d that goes in) | hole 0.3 too small | the same, and shaft 0.1 a side too thick")
    with mp.get_context("fork").Pool(4) as p: [print(q, flush=True) for q in p.imap(job, J)]
