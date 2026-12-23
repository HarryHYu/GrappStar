"""Would it help to turn ONE drill at a time (new wires)? The dart stands on three points: the round nose and the two drill points. So the weight on each point follows from the levers alone,
whoever turns. When the turning drill is ahead by some mm, the dart rolls towards it and the balance point moves over. Run: python one_drill.py"""
import os; os.environ.setdefault("DART", "out37")
from sit import *
import trimesh
def tip_y():
    v = np.array(trimesh.load(K + "drill_leg_R_auger.stl").vertices, float); q = "drill_leg_R_auger"; off = np.zeros(3)
    while q: off = off + np.array(PP[q]["pos"], float); q = PP[q].get("parent")
    v = v + off; return float(np.mean(v[v[:, 0] > v[:, 0].max() - .5][:, 1]))
Y = abs(tip_y()); q0 = levers(STOP, False); g = q0["nose_up"]; h = rot(H2, g); k = h[:, 1].argmin(); N0 = np.array([h[k][0], 0., 0.]); z0 = h[k][1]
t = rot(tip(STOP), g); c = rot(cg(STOP), g); T1, T2, C = np.array([t[0], Y, 0.]), np.array([t[0], -Y, 0.]), np.array([c[0], 0., c[1] - z0])
def shares(lead):
    """point 1 is `lead` mm deeper along its drill: turn the dart (small, exact) so that nose, point 1 (deeper) and point 2 are where the ground lets them; then levers in the level plane"""
    dz = lead * math.sin(R(q0["drill_deg"])); a = math.asin(dz / (2 * Y)); ca, sa = math.cos(a), math.sin(a); Rx = np.array([[1, 0, 0], [0, ca, sa], [0, -sa, ca]]); p = [Rx @ x for x in (N0, T1, T2, C)]
    A = np.array([[1, 1, 1], [x[0] for x in p[:3]], [x[1] for x in p[:3]]]); return np.linalg.solve(A, [W, W * p[3][0], W * p[3][1]]), math.degrees(a)
if __name__ == "__main__":
    print(f"points {2*Y:.0f} mm apart, drill {q0['drill_deg']:.0f} deg to the ground, balance point {C[2]:.0f} mm high")
    for lead in (0, 2, 5, 10, 15, 20):
        (n, a, b), roll = shares(lead); s = math.sin(R(q0["drill_deg"])); print(f"  turning drill {lead:2d} mm ahead: dart rolls {roll:4.1f} deg, on the turning point {a:.2f} N, on the still one {b:.2f} N; along the turning drill {a*s:.2f} N = {a/shares(0)[0][1]:.2f} times")
    print(f"twist: one drill alone is not balanced. It can roll the dart from {1000*2*q0['down']*Y/1e3:.0f} N mm on; the program lets a drill turn with up to 87 N mm")
