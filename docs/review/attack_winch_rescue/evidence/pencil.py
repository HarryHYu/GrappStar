"""Where in a turn does the pencil stop the crank, and how much line runs out until then?   REPO=<folder with base/ and docs/next_version/winch_rescue> GRAPPSTAR_BUILD=D51 python pencil.py"""
import os, sys, math
R = os.environ["REPO"]; os.chdir(R+"/base"); sys.path.insert(0, R+"/docs/next_version/winch_rescue")
import parts as X
from cad.lib import prim, tf
P = X.S._P(); ms = X.winch(P); fr = next(s for n, s, _ in ms if n == "winch_frame"); deck = [s for n, s, _ in X.cart() if n == "deck"][0]; rest = [s for n, s, _ in ms if n not in ("crank", "pencil", "winch_frame")]
hit = {}
for a in range(0, 360, 3):
    k = tf.mul(X.ON_CART, X.crank_place(P, a)); p = prim.place(prim.cyl(3.5, 95.0, x=X.PEN_R, z=-25.0), k)
    q = {"frame": (p ^ fr).volume(), "deck": (p ^ deck).volume(), "other": sum((p ^ s).volume() for s in rest)}; b = p.bounding_box()
    hit[a] = {n: round(v) for n, v in q.items() if v > 1}
    if a % 30 == 0: print("angle", a, "pencil at x", round((b[0]+b[3])/2), "z", round((b[2]+b[5])/2), "y", round(b[1]), "to", round(b[4]), hit[a])
bad = [a for a in hit if hit[a]]; free = [a for a in hit if not hit[a]]
print("pencil can not be in at angles", (min(bad), max(bad)) if bad else None, bad); print("free for", len(free)*3, "of 360 degrees")
L = len(free)*3/360*140; print(f"put in at a random place the crank comes back 0 to {len(free)*3} degrees, that is 0 to {L:.0f} mm of line, middle {L/2:.0f} mm")
print("share of places where the line keeps its pull (tight line gives 10 to 30 mm):", [round(100*g/L) for g in (10, 30)], "%")
