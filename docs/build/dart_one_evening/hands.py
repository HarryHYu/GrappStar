"""Can the page "Five minutes" be done as it says? On the shapes of the printed plastic dart (kedge/out37), whole dart, no motors.  python hands.py -> hands.txt"""
from paths import *
o = []; say = lambda t, w: (o.append(f"{t}: "+("free" if not w else "; ".join(f"{k} {v[0]} mm3, {v[1]:g} mm before the end" for k, v in sorted(w.items(), key=lambda q: -q[1][0])[:4]))), print(o[-1], flush=True))
sides = arm("L")+arm("R")+["cap_L", "cap_R", "leg_coupler_L", "leg_coupler_R", "righting_leg"]; body = ["frame", "leg_carrier", "deck", "deck2", "coupler_L", "coupler_R", "hatch", near(23, 0, -14)]
say("number 8: tail cover off, arms and leg on, folded", way(["tail_plate"], body+["cover_top", "cover_belly"]+sides, (1, 0, 0), 30, step=1))
say("number 8: then the belly cover out at the tail, arms and leg on, folded", way(["cover_belly"], body+["cover_top"]+sides, (1, 0, 0), 150, step=1))
low = lambda n: float(M(n).bounds[0][2]); b = M("leg_carrier").bounds
o.append(f"number 9: the holder is {b[1][0]-b[0][0]:.0f} long, {b[1][1]-b[0][1]:.0f} wide; its underside at z {b[0][2]:.1f}, the belly cover's at {low('cover_belly'):.1f}: a finger reaches it when the cover is off"); print(o[-1])
a = trimesh.util.concatenate([M(n) for n in body[:-1]+["cover_top", "cover_belly", "tail_plate"]+sides]).bounds; o.append(f"dart folded, without nose: {a[1][0]-a[0][0]:.0f} x {a[1][1]-a[0][1]:.0f} mm, so it lies in the photo frame of the page (184 x 74)"); print(o[-1])
open(HERE+"/hands.txt", "w").write("\n".join(o)+"\n")
