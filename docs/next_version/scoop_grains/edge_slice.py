"""Only the front of the blade, 5 mm wide, in nearly real sand (0.8 mm). Pulled level with the tip at a fixed depth: which way does the sand push it, and how much does the thickness of the edge matter?
python edge_slice.py [mu mur mu_plastic]. Forces are given for the whole nose, 150 mm wide."""
from run import *
from concurrent.futures import ThreadPoolExecutor
d, k, Ly = .0008, 2e6, .005; os.environ["OMP_NUM_THREADS"] = "1"
def wedge(e, ang=28., L=30., t=2.):
    """tip at (0,0), blade goes back and up; e thick at the tip, t thick after 30 mm; flat on top as in scoop_cad"""
    P = np.array([(x, y, z) for y in (-6, 6) for x, z in ((0, 0), (0, -e), (-L, 0), (-L, -t))], float); m = trimesh.convex.convex_hull(P); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang), [0, 1, 0])); m.apply_translation([0, 0, -m.vertices[:, 2].min()]); f = f"{DEM}/wedge_{e}.stl"; m.export(f); return f
def main(mu=.5, mur=.4, mub=.35):
    b = bed("slice", d, .03, Ly, .035, .6, .3, k=k, rho=2650); b = tile(b, "slice4.txt", 4, .03, Ly); a = grains(b); top = np.percentile(a[:, 2], 99) + d / 2
    def one(q):
        e, z = q; n = f"edge_{e}_{z}_{mu}_{mur}_{mub}"; r = go(n, **{"in": b}, Lx=.12, Ly=Ly, pery=1, perx=0, mu=mu, mur=mur, mu_body=mub, k=k, rho=2650, dt=step(d * .9, k, 2650), T=.3, stl=wedge(e), sdf=.00015, carve=1, bx=.04, bz=top - z * 1e-3, vx=.15, ahead=.045, behind=.036, every=.003, out=n); s = r["x"] - .04 > .02; return q, r["Fz"][s].mean() * .15 / Ly, -r["Fx"][s].mean() * .15 / Ly
    with ThreadPoolExecutor(4) as ex:
        for (e, z), up, back in ex.map(one, [(e, z) for z in (3, 8, 15) for e in (.1, .3, .5, 1., 2.)]): print(f"edge {e} mm, tip {z} mm deep: sand pushes it {'up' if up > 0 else 'down'} with {abs(up):.2f} N, back with {back:.2f} N", flush=True)
if __name__ == "__main__": main(*map(float, sys.argv[1:]))
