"""The new numbers for the second version -> new_numbers.json, .txt. CALCULATED FROM GUESSES.  python run.py"""
import json; from core import *
D = {}; o = []; OLD = json.load(open(HERE+"/../note/paper_numbers.json")); show = lambda v: " / ".join(f"{x:5.1f}" for x in v)
A = {c: crowd(c) for c in (1, 2, 3)}
def three(**a):
    r = []
    for c in (1, 2, 3): crowd(c, n=100); r.append(saved(*A[c], **a))
    return r


bad = max(abs(OLD[a+str(c)]-v[0]) for a, q in (("line55_", dict(h=.55)), ("base", {}), ("line8_", dict(h=.08)), ("hold110_", dict(hold=110.)), ("best_", dict(h=.08, sits=.9))) for c, v in zip((1, 2, 3), three(**q))); o.append(f"check: largest difference to the numbers of the first version {bad:.3f}")
o.append("\n1. HEIGHT AGAINST STRENGTH, anchor sits in 60 of 100. Saved of 100, sets 1 / 2 / 3"); o.append("  line cm"+"".join(f"{f'{H:g} N':>24s}" for H in (27.5, 55, 110, 220))+"    gain by twice the strength   gain by 8 cm"); low = [v[0] for v in three(h=.08)]
for h in HEIGHTS:
    v = {H: [x[0] for x in three(h=h, hold=H)] for H in (27.5, 55., 110., 220.)}; two = [b-a for a, b in zip(v[55.], v[110.])]; down = [b-a for a, b in zip(v[55.], low)]; o.append(f"  {100*h:4.0f}   "+"".join(f"{show(v[H]):>24s}" for H in v)+f"{show(two):>28s}{show(down):>24s}")
    for i in range(3): D[f"g{100*h:.0f}_{i+1}"], D[f"g{100*h:.0f}x2_{i+1}"], D[f"two{100*h:.0f}_{i+1}"], D[f"down{100*h:.0f}_{i+1}"] = v[55.][i], v[110.][i], two[i], down[i]
o.append("\n2. SET 3 WITH A DRAG FOR CLIMBING. Good anchor (sits 90, 55 N), then sits 60 with 55 N and 110 N. Columns: line at "+", ".join(f"{100*h:.0f}" for h in HEIGHTS)+" cm")
for how in climb:
    w, k = crowd(3, how); o.append(f"  {how:16s} need more than reversing: {100*k.mean():.0f} of 100")
    for nm, q in (("good", dict(sits=.9)), ("55 N", {}), ("110 N", dict(hold=110.))): v = [saved(w, k, h=h, **q)[0] for h in HEIGHTS]; o.append(f"    {nm:8s}"+"".join(f"{x:6.1f}" for x in v)); D.update({f"{how.split()[0]}_{nm.split()[0]}_{100*h:.0f}": x for h, x in zip(HEIGHTS, v)})
o.append("\n3. THE LINE SLOPES TO THE ANCHOR, anchor sits 90, 55 N. Saved of 100, sets 1 / 2 / 3"); o.append("  line cm   angle"+"".join(f"{n:>24s}" for n in ("level", "exit over front axle", "half wheelbase behind", "10 cm in front", "over axle, hold falls")))
for h in HEIGHTS:
    v = [three(h=h, sits=.9, **q) for q in ({}, dict(slope=True), dict(slope=True, behind="half"), dict(slope=True, behind=-.1), dict(slope=True, loss=True))]; o.append(f"  {100*h:4.0f}   {v[1][0][2]:5.0f}  "+"".join(f"{show([x[0] for x in y]):>24s}" for y in v))
    for nm, y in zip(("lev", "slo", "half", "front", "loss"), v): D.update({f"{nm}{100*h:.0f}_{i+1}": y[i][0] for i in range(3)})
    D[f"angle{100*h:.0f}"] = v[1][0][2]
o.append("\n3b. TURNING WHEELS TIP OVER THE AXLE, level line, sits 60: 55 N, 110 N, gain; then sits 90, 55 N")
for h in HEIGHTS:
    v = [[x[0] for x in three(h=h, axle=True, **q)] for q in ({}, dict(hold=110.), dict(sits=.9))]; o.append(f"  {100*h:4.0f}   "+"".join(f"{show(x):>24s}" for x in (v[0], v[1], [b-a for a, b in zip(v[0], v[1])], v[2])))
    for i in range(3): D[f"axle{100*h:.0f}_{i+1}"], D[f"axle{100*h:.0f}x2_{i+1}"], D[f"axlegood{100*h:.0f}_{i+1}"] = v[0][i], v[1][i], v[2][i]
o.append("\n4. BOTH TOGETHER, set 3 (climbing, sloping line, hold falls, exit over the front axle): "); w, k = crowd(3, "climbing")
for nm, q in (("sits 90, 55 N", dict(sits=.9)), ("sits 60, 55 N", {}), ("sits 60, 110 N", dict(hold=110.))): v = [saved(w, k, h=h, slope=True, loss=True, **q)[0] for h in HEIGHTS]; o.append(f"    {nm:16s}"+"".join(f"{x:6.1f}" for x in v)); D.update({f"both_{nm.split()[1].strip(',')}_{nm.split()[2]}_{100*h:.0f}": x for h, x in zip(HEIGHTS, v)})
o.append("\n6. WEAK ANCHORS, line at 55 cm, sits 60. More saved by twice the strength | by the line at 8 cm; the same if turning wheels tip over the axle | and pulling back in place of forward: see 7")
for H in (6, 8, 10, 12, 15, 20, 27.5, 55):
    r = []
    for ax in (False, True): b, t, l = ([x[0] for x in three(axle=ax, **q)] for q in (dict(h=.55, hold=H), dict(h=.55, hold=2.*H), dict(h=.08, hold=H))); r += [[y-x for x, y in zip(b, t)], [y-x for x, y in zip(b, l)]]
    o.append(f"  {H:4g} N "+" | ".join(f"{show(v):>22s}" for v in r)+"   first: "+", ".join("line" if all(y > x for x, y in zip(*r[i:i+2])) else "strength" if all(y < x for x, y in zip(*r[i:i+2])) else "mixed" for i in (0, 2)))
    for i in range(3): D[f"weak{H:g}_two_{i+1}"], D[f"weak{H:g}_line_{i+1}"] = r[0][i], r[1][i]
o.append("\n7. Of 100 that need more than reversing: need more than two thirds of the tipping pull | more than all of it | the same two over the axle"); 
for h in (.55, .18, .08):
    v = [[x[1] for x in three(h=h, part=p, axle=a)] for a in (False, True) for p in (2/3, 1.)]; o.append(f"  {100*h:4.0f} cm "+" | ".join(f"{show(x):>22s}" for x in v))
    for i in range(3): D[f"need{100*h:.0f}_{i+1}"], D[f"needall{100*h:.0f}_{i+1}"] = v[0][i], v[1][i]
o.append("  Anchor behind the rover, sits 90, 55 N, line at 18 and 8 cm:")
for h in (.18, .08): v = [x[0] for x in three(h=h, sits=.9, rear=True)]; o.append(f"  {100*h:4.0f} cm {show(v)}"); D.update({f"rear{100*h:.0f}_{i+1}": v[i] for i in range(3)})
v = []
for c in (1, 2, 3): crowd(c, n=100); v.append(good(pc(play(A[c][0], P, **M["today + alarm + back out"])))); D[f"todayalarm{c}"] = v[-1]
o.append(f"  today's launcher with alarm and reversing, of 100 that cannot go on forward: {show(v)}"); t = lambda a: np.tan(np.radians(a))
for kg in (5, 10, 20): f = kg*G*(np.sin(np.radians(17))-t(15)*np.cos(np.radians(17)))/(1-t(17)/t(35)); D[f"real{kg}"] = f; o.append(f"  the one real machine, if it had {kg} kg: a level hold of {f:.1f} N is enough for 17 in place of 15 degrees")
P["alarm"] = 1/3; o.append("\n5. THE ALARM IS IN TIME IN 33 AND NOT 60 OF 100, sets 1 / 2 / 3"); B = {c: crowd(c) for c in (1, 2, 3)}; L = M["light launcher, cocked by hand"]; back = []
for c in B: w = crowd(c)[0]; x = play(w, P, **L); back.append(100*(x[B1] | x[B2]).mean()); D[f"back33_{c}"] = back[-1]
o.append(f"  alarm and driving back, of 100 that cannot go on forward: {show(back)}")
for nm, q in (("a33g55", dict(h=.55)), ("a33g18", {}), ("a33g18x2", dict(hold=110.)), ("a33g8", dict(h=.08)), ("a33good55", dict(h=.55, sits=.9)), ("a33good8", dict(h=.08, sits=.9))):
    v = []
    for c in (1, 2, 3): crowd(c, n=100); v.append(saved(*B[c], **q)[0]); D[f"{nm}_{c}"] = v[-1]
    o.append(f"  {nm:10s} {show(v)}")
o = "CALCULATED FROM GUESSES\n"+"\n".join(o); print(o); open(HERE+"/new_numbers.txt", "w").write(o+"\n"); json.dump({a: round(float(b), 3) for a, b in D.items()}, open(HERE+"/new_numbers.json", "w"), indent=0)
