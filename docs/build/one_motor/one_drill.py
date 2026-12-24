"""Would a film of the plastic dart with ONE drill turning on a cable show something true?  python one_drill.py -> one_drill.txt   CALCULATED"""
import sys, os, math, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../dart_one_evening"); from paths import M; import trimesh, flip
o = []; say = lambda t: (o.append(t), print(t)); m, c = flip.weigh(True, True); m += abs(M("righting_leg").volume)*1.24e-3+12; W = m/1000*9.81
a = trimesh.util.concatenate([M("drill_leg_L"), M("drill_leg_L_auger")]); tip = a.vertices[a.vertices[:, 0].argmax()]; ang = math.radians(49.75); d = tip-np.array([50, tip[1], 11.]); T = np.array([50+d[0]*math.cos(ang)+d[2]*math.sin(ang), tip[1], 11-d[0]*math.sin(ang)+d[2]*math.cos(ang)])
B = np.vstack([M(k).vertices for k in ("frame", "cover_belly", "cap_L", "cap_R", "tail_plate")]); low = B[:, 2].min(); e = np.abs(B[B[:, 2] < low+.6][:, 1]).max()
say(f"plastic dart, no cells, one drill motor (12 g): {m:.0f} g; point of the lowered drill at x {T[0]:.0f}, y {T[1]:.0f}, z {T[2]:.0f}; belly at z {low:.0f}, it stands on a strip {2*e:.0f} mm wide")
F = W*e/(abs(T[1])+e); say(f"it tips sideways when the drill's point pushes back with more than {F:.2f} N = {F/9.81*1000:.0f} g; tail lifts at {W*(c[0]-15)/(T[0]-15)/9.81*1000:.0f} g. The hand test asks for 150 g")
for q in (.02, .05, .13): r = q*math.cos(ang); say(f"drill needs {q:.2f} N m to turn: {r:.3f} N m try to roll the dart, its weight holds against it with {W*e/1000:.3f}: {'it rolls' if r > W*e/1000 else 'it stays'}")
open(H+"/one_drill.txt", "w").write("\n".join(o)+"\n")
