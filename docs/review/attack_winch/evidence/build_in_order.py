"""The book's order (page 5, then page 7) with the real meshes: every piece comes in along a straight or turning way; smallest gap on the way, and what fits the wrong way round."""
from wlib import *
from wlib import S as P0
fr, sh, dr, pl, ci, co, ck = (P0[k] for k in ("frame", "shaft", "drum", "plate", "cin", "cout", "crank")); fd, fc = P0["fdrum"], P0["fcol"]
mv = lambda s, x=0, y=0, z=0: s.translate((float(x), float(y), float(z)))
def way(s, path, others, tag, tol=.3):
    """path: list of moves (functions or offsets) from far to home"""
    hit = {}; gap = (99, None)
    for i, q in enumerate(path):
        t = q(s) if callable(q) else mv(s, *q)
        for k, o in others.items():
            v = ov(t, o)
            if v > tol: hit.setdefault(k, []).append((i, round(v, 1)))
            elif i < len(path)-1:
                g = t.min_gap(o, 8.)
                if g < gap[0]: gap = (round(g, 2), k)
    print(f"  {tag}: "+("FREE" if not hit else "HITS "+"; ".join(f"{k} at steps {v[0][0]} to {v[-1][0]}, up to {max(q[1] for q in v)} mm3" for k, v in hit.items()))+f", smallest gap on the way {gap[0]} to {gap[1]}")
    return not hit
line = lambda d, L, n: [tuple(np.array(d, float)*(L*(1-i/n))) for i in range(n+1)]
print("STEP 3: drum and collar into the wide space")
for nm, d in (("from above", (0, -1, 0)), ("from behind", (-1, 0, 0)), ("from above and behind", (-.7, -.7, 0))):
    both = dr+ci; way(both, [tuple(np.array(q)+np.array((0, 0, 3.))) for q in line(d, 90, 45)], {"frame": fr}, f"both together, teeth in teeth, {nm}, 3 mm toward the round opening"); way(both, line(d, 90, 45), {"frame": fr}, f"the same without the 3 mm")
print("   free room along the shaft: walls", W._cheeks(m["P"])["mid"][1]-W._cheeks(m["P"])["far"][0], " drum+collar in teeth", bb(dr+ci)[5]-bb(dr+ci)[2])
print("STEP 4: shaft from the round opening's side, six sided end first; the collar held where the finger will be, half way (z +2)")
def shaftway(col, zc, lab, wid=0.):
    best = {}
    for dz in np.arange(150, -.1, -2.):
        r = min(((ov(Rz(mv(sh, 0, 0, dz), a), col), a) for a in np.arange(0, 180, 6)), key=lambda q: q[0]) if dz < 60 else (ov(mv(sh, 0, 0, dz), col), 0); best[dz] = (round(r[0], 1), r[1])
    print("  ", lab, "worst overlap with the best turning angle:", max(v[0] for v in best.values()), "mm3; angles", [(int(k), int(v[1])) for k, v in best.items() if k % 10 == 0 and k < 60])
shaftway(mv(co, 0, 0, 0), 0, "through the collar,")
for k, o in (("frame", fr), ("drum", dr)):
    v = [(round(ov(mv(sh, 0, 0, dz), o), 1), min(8, mv(sh, 0, 0, dz).min_gap(o, 8.))) for dz in np.arange(150, -.1, -2.)]; print(f"   past the {k}: overlap {max(q[0] for q in v)}, smallest gap {min(q[1] for q in v):.2f}")
for dy in (.3, .6, 1., 2.): print(f"   drum hanging {dy} mm too low while the shaft comes in: overlap", round(max(ov(mv(sh, 0, 0, dz), mv(dr, 0, dy, 0)) for dz in np.arange(60, -.1, -4.)), 1), "mm3")
print("STEP 5: round plate"); way(pl, line((0, 0, 1), 30, 30), {"frame": fr, "shaft": sh}, "along the shaft")
print("   other angles in which it goes flat onto the wall (peg finds a hole):", [a for a in range(0, 360, 5) if min(ov(Rz(pl, a+e), fr) for e in (-1, 0, 1)) < 1])
fl = pl.mirror((0, 0, 1)).mirror((1, 0, 0)).translate((0, 0, bb(pl)[2]+bb(pl)[5])); print("   turned over: least overlap over all angles", round(min(ov(Rz(fl, a), fr) for a in range(0, 360, 3)), 1), "mm3")
print("STEP 6: crank"); ck = min((Rz(ck, a) for a in np.arange(-6, 6.1, .5)), key=lambda s: ov(s, sh)); print("   overlap at its best angle", round(ov(ck, sh), 2)); bent = m["D"].crank_solid(m["P"], bent=1.05).rotate((180, 0, 0)).translate((0, 0, float(W.CRANK_FACE))); way(bent, line((0, 0, -1), 30, 30), {"shaft": sh, "frame": fr}, "onto the six sides, its tongue bent 1.05 mm by the shaft"); free_ = m["D"].crank_solid(m["P"]).rotate((180, 0, 0)).translate((0, 0, float(W.CRANK_FACE))); print("   tongue in the groove, pulled outward by 0.2, 0.5, 1, 2, 4 mm: overlap", [round(ov(free_.translate((0, 0, -d)), sh), 1) for d in (.2, .5, 1., 2., 4.)], "mm3 (it holds); in each of the six positions", [round(ov(Rz(free_, a), sh), 2) for a in range(0, 360, 60)]); T_ = m3.Manifold.cylinder(12, 1.5, 1.5, 16); print("   screw M3 through the crank into the shaft, six positions: room round its middle", [round(ov(Rz(T_.rotate((-90, 0, 0)).translate((0, 3.8, float(W.GEAR_SCR_Y))), 0), Rz(free_, 0)), 1)]); print("   whole turn past the frame: smallest gap", round(min(Rz(ck, a).min_gap(fr, 40.) for a in range(0, 360, 10)), 1))
b = bb(ck); print("   crank's hub z", 20.0, "to", b[5], "; shaft's six sides z", bb(sh)[2], "; can slide off by hand: nothing behind it" )
fo = ck.mirror((0, 0, 1)).mirror((0, 1, 0)).translate((0, 0, b[2]+b[5]))
turned = fo.translate((0, 0, 20.-bb(fo)[2])); print("   crank turned over, handle to the winch: box z", bb(turned)[2], "to", bb(turned)[5], "; frees the frame at", [a for a in range(0, 360, 60) if ov(Rz(turned, a), fr) < 1], "degrees")
print("WRONG WAY ROUND")
c0 = (bb(ci)[2]+bb(ci)[5])/2
rc = ci.mirror((0, 0, 1)).mirror((1, 0, 0)).translate((0, 0, 2*c0)); print("   collar turned round, teeth to the crank: on the coarse screw least overlap", round(min(ov(Rz(rc, a).translate((0, 0, d)), sh) for a in np.arange(0, 180, 3) for d in (0, -3, -5.5, -8, -20)), 1), "mm3; in the frame", round(ov(rc.translate((0, 0, -2.)), fr), 1))
d0 = (bb(dr)[2]+bb(dr)[5])/2; rd = dr.mirror((0, 0, 1)).mirror((1, 0, 0))
for z0 in (d0, d0+2, d0+4): q = rd.translate((0, 0, 2*d0+(z0-d0))); print(f"   drum turned round, moved {z0-d0:.0f}: shaft {ov(q, sh):.1f}, frame {ov(q, fr):.1f}, plate {ov(q, pl):.1f} mm3")
