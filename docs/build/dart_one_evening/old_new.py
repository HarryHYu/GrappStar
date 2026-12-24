"""Numbers behind page 1 of the evening: is the printed dart (kedge/pack_v37) the one in the pictures, where does the newest drawing (out39) differ, what goes in the wrong way round, how much room has each joint.
python old_new.py -> old_new.txt, about 80 s.  mm and mm3, from the drawing: a print is always a little off"""
import itertools; from paths import *; import trimesh.transformations as T
K = HERE+"/../../../kedge/"; J9 = {p["name"]: p for p in json.load(open(K+"out39/parts.json"))["parts"]}; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); o = []
def say(t): o.append(t); print(t, flush=True)
def M9(n): p = J9[n]; d = np.load(f"{K}out39/{n}.npz"); q = J9[p["parent"]] if p.get("parent") else p; return trimesh.Trimesh(np.asarray(d["v"], float)+np.array(q.get("pos") or (0, 0, 0)), d["f"], process=False)
def rot(n, ax=None): m = M(n).copy(); c = m.bounds.mean(0); ax and m.apply_transform(T.rotation_matrix(math.pi, ax, c)); m.apply_translation(c-m.bounds.mean(0)); return m
def least(m, inn, xs=(-.4, 0, .4), ys=(-.3, 0, .3), zs=(-.4, 0, .4)):
    "smallest overlap when the piece may shift a little"
    a = m_(m); B = [m_(M(k)) for k in inn]; b = 1e9
    for d in itertools.product(xs, ys, zs):
        q = a.translate(tuple(map(float, d))); b = min(b, sum(float((q^k).volume()) for k in B))
        if b < .02: return 0.
    return b
def room(n, inn, d):
    a = m_(M(n)); B = [m_(M(k)) for k in inn]; f = lambda t: sum(float((a.translate(tuple(np.array(d, float)*t))^b).volume()) for b in B); lo, hi = 0, 1.5
    for _ in range(6): m = (lo+hi)/2; lo, hi = (m, hi) if f(m) < .03 else (lo, m)
    return lo
def catches(drill, body):
    "how many of 18 positions of the drill touch the body while the arm swings out"
    h, big = 0, 0
    for s in range(0, 360, 20):
        m = drill.copy(); m.apply_transform(T.rotation_matrix(math.radians(s), X, (0, 23, 11))); w = 0
        for d in range(0, 51, 5): q = m.copy(); q.apply_transform(T.rotation_matrix(math.radians(d), Y, (50, 0, 11))); w = max(w, float((m_(q)^body).volume()))
        h += w > .05; big = max(big, w)
    return h, big
if __name__ == "__main__":
    say("PIECE BY PIECE. printed file against the pictures of the evening (out37), then against the newest drawing (round 11): plastic only in the old one / only in the new one")
    for n in ("frame", "cover_top", "cover_belly", "tail_plate", "righting_leg", "deck", "drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger", "deck2", "hatch", "leg_carrier", "coupler_L", "coupler_R", "leg_coupler_L", "leg_coupler_R", "cap_L", "cap_R"):
        a, b = M(n), M9(n); s = trimesh.load(f"{K}pack_v37/{n}.stl", force="mesh"); x, y = m_(a), m_(b); lo, hi = (x-y), (y-x); big = max(lo.decompose()+hi.decompose(), key=lambda q: q.volume(), default=None); bb = np.round(big.bounding_box(), 0) if big is not None and big.volume() > .4 else None
        say(f"  {n:18} evening pictures {'the same' if abs(s.volume-a.volume) < .5 and np.allclose(np.sort(s.extents), np.sort(a.extents), atol=.02) else 'DIFFERENT'} | round 11: "+("the same" if lo.volume()+hi.volume() < .1 else f"old {lo.volume():.0f} / new {hi.volume():.0f}"+(f", biggest at x {bb[0]:.0f}..{bb[3]:.0f} y {bb[1]:.0f}..{bb[4]:.0f} z {bb[2]:.0f}..{bb[5]:.0f}" if bb is not None else "")))
    F, F9 = m_(M("frame")), m_(M9("frame")); D, D9 = M("drill_leg_L_auger"), M9("drill_leg_L_auger")
    say("DRILL AGAINST THE REAR CORNER, positions of 18 that touch: "+", ".join(f"{t} {h} (most {v:.0f} mm3)" for t, (h, v) in (("old drill old body", catches(D, F)), ("NEW drill OLD body", catches(D9, F)), ("new drill new body", catches(D9, F9)))))
    say("WRONG WAY ROUND, smallest overlap. 0 = goes in and nobody notices, over 2 = it stops")
    B = ["frame", "leg_carrier", "hatch", "coupler_L", "coupler_R"]; r = M("drill_leg_R_auger").copy(); r.apply_translation(D.bounds.mean(0)-r.bounds.mean(0))
    for t, v in (("lower tray upside down", least(rot("deck", X), ["frame"])), ("lower tray back to front", least(rot("deck", Z), ["frame"])), ("upper tray upside down", least(rot("deck2", X), ["frame"])), ("upper tray back to front", least(rot("deck2", Z), ["frame"])), ("right drill on left arm", least(r, ["drill_leg_L"])),
                 ("round shaft, wrong end first", least(rot("coupler_L", Z), ["frame", "hatch"])), ("round shaft, flat side down, lid on", least(rot("coupler_L", Y), ["frame", "hatch"])), ("six-sided piece, wrong end first", least(rot("leg_coupler_L", Z), ["frame", "righting_leg"])), ("lid back to front", least(rot("hatch", Z), B[:2]+B[3:], (-4, -2, 0, 2, 4))),
                 ("holder turned round", least(rot("leg_carrier", Z), ["frame"], (-4, -2, 0, 2, 4))), ("belly cover back to front", least(rot("cover_belly", Z), B)), ("top cover back to front", least(rot("cover_top", Z), B)), ("tail cover upside down, trays in", least(rot("tail_plate", X), ["frame", "cover_top", "cover_belly", "deck", "deck2"]))): say(f"  {t:38} {v:.1f}")
    say("ROOM ON ONE SIDE, mm")
    for t, n, inn, d in (("six-sided piece in the leg", "leg_coupler_L", ["righting_leg"], X), ("top cover, sideways, last 4 mm", "cover_top", ["frame"], Y), ("arm on the round shaft", "drill_leg_L", ["coupler_L"], X), ("leg between its two walls", "righting_leg", ["frame"], Y), ("cap's feet", "cap_L", ["frame"], X), ("belly cover, sideways", "cover_belly", ["frame"], Y), ("lower tray, sideways", "deck", ["frame"], Y),
                         ("drill on its arm", "drill_leg_L_auger", ["drill_leg_L"], Y), ("holder, sideways", "leg_carrier", ["frame"], Y), ("upper tray, sideways", "deck2", ["frame"], Y)): say(f"  {t:38} {room(n, inn, d):.2f}")
    say("WHAT SNAPS, by hand (plain plastic 50 MPa along the layers, 27 across, bending at the root)")
    for t, w, h, L, s in (("a lid tongue (2.05 x 1.6, 4.4 long)", 2.05, 1.6, 4.4, 50), ("a tray's end tongue (2.0 x 1.2, 2 long)", 2., 1.2, 2., 50), ("the cap's long finger (6 x 4.7, 13.5 long)", 6., 4.7, 13.5, 27)): say(f"  {t:44} {s*w*h*h/6/L/9.81:.1f} kg at its tip")
    open(HERE+"/old_new.txt", "w").write("\n".join(o)+"\n")
