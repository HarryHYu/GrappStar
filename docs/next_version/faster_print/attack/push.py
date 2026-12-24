"""How far does the top of a tall part move when the nozzle pushes it with 3 N, near the end of the print? Beam with the real cross sections, PLA 2500 MPa (PPA-CF across the layers 4300). python push.py"""
import sys, os, json; from attack import *
import manifold3d as m3, trimesh
out = {}
for f in FILES:
    for n, v, t in R.read(path(f)):
        lo, hi = v.min(0), v.max(0); h = hi[2] - lo[2]
        if h < 50: continue
        T = trimesh.Trimesh(v, t, process=True); M = m3.Manifold(m3.Mesh(np.asarray(T.vertices, np.float32), np.asarray(T.faces, np.uint32))); dz, mv, worst = .5, 0., (0, 0)
        E = 4300. if "PPA" in f else 2500.
        for z in np.arange(dz / 2, h, dz):
            I = np.zeros((2, 2)); A = 0; c = np.zeros(2); P = [np.asarray(p) for p in M.slice(lo[2] + z).to_polygons()]
            for p in P:
                q = np.roll(p, -1, 0); k = p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]; A += k.sum() / 2; c += ((p + q) * k[:, None]).sum(0) / 6
                I[0, 0] += ((p[:, 0]**2 + p[:, 0]*q[:, 0] + q[:, 0]**2) * k).sum() / 12; I[1, 1] += ((p[:, 1]**2 + p[:, 1]*q[:, 1] + q[:, 1]**2) * k).sum() / 12
                I[0, 1] += ((p[:, 0]*q[:, 1] + 2*p[:, 0]*p[:, 1] + 2*q[:, 0]*q[:, 1] + q[:, 0]*p[:, 1]) * k).sum() / 24
            if A < .5: continue
            c /= A; I[1, 0] = I[0, 1]; I -= A * np.outer(c, c); i = max(np.linalg.eigvalsh(I)[0], 1e-3); mv += 3 * (h - z)**2 / (E * i) * dz
        out.setdefault(os.path.basename(f), {})[n] = dict(high=round(float(h)), moves_mm=round(float(mv), 2)); print(f"{mv:6.2f} mm  {h:4.0f} high  {n:22s} {os.path.basename(f)}", flush=True)
json.dump(out, open(H + "/push.json", "w"), indent=1)
