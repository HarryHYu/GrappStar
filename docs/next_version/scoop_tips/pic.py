"""tips.png: how it lies, how the V helps.   python pic.py"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from tip3d import *; from mpl_toolkits.mplot3d.art3d import Poly3DCollection
plt.rcParams.update({"font.size": 10, "font.family": ["Liberation Sans", "DejaVu Sans"]})
def lie(p, roll, extra=()):
    b = body(p, extra); so, st, mu = sands()[5]; X, R = start(b, roll, .001); return mesh(p), b, R, X
f = plt.figure(figsize=(9.6, 3.3)); V = math.radians(20)
for i, (q, roll, t, c) in enumerate((({}, 3, "Set down straight:\nit digs in", "#1f5fa8"), ({}, 62, "Tipped onto one edge:\nit may slide on its side", "#b0531f"), (dict(vee=V, nose_g=50.), 3, "New shape: a flat V,\nboth sides 20 degrees up", "#1f7a4d"))):
    m, b, R, X = lie(SC.par(.8125, edge=.32, **q), roll); v = ((m.vertices-b["com"])/1e3@R.T+X)*1e3; T = v[m.faces]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n = n/(np.linalg.norm(n, axis=1)[:, None]+1e-12); s = .55+.45*np.clip(n@np.array([.5, -.45, .74]), 0, 1); C_ = np.array(matplotlib.colors.to_rgb(c)); ax = f.add_axes([.33*i, -.06, .34, .92], projection="3d", computed_zorder=False)
    g = [[-140, -110, 0], [140, -110, 0], [140, 110, 0], [-140, 110, 0]]; ax.add_collection3d(Poly3DCollection([g], fc="#ead9ae", ec="none", zorder=0)); ax.add_collection3d(Poly3DCollection(T, fc=np.clip(s[:, None]*C_*1.15, 0, 1), ec="none", zorder=2))
    ax.set_xlim(-105, 105); ax.set_ylim(-105, 105); ax.set_zlim(0, 130); ax.set_box_aspect((210, 210, 130), zoom=1.22); ax.view_init(16, -28); ax.axis("off"); f.text(.02+.33*i, .97, t, va="top", fontweight="bold", color=c)
f.savefig(H+"/tips.png", dpi=170)
