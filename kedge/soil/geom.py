"""1. The drill and the resting dart, MEASURED in the v37 meshes (kedge/out37, read only).
Run: <kedge>/.venv/bin/python -W ignore geom.py  -> geom.json next to this file"""
import json, math, os, numpy as np, trimesh
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out37"); J = json.load(open(O + "/parts.json")); P = J["P"]; ZG = J["ground"]
parts = {p["name"]: p for p in J["parts"]}
def M(n):
    z = np.load(f"{O}/{n}.npz"); k = list(z.keys()); return trimesh.Trimesh(z[k[0]], z[k[1]], process=True)
th = math.radians(P["DEPLOY_DEG"]); c, s = math.cos(th), math.sin(th)
R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])            # RotY(+deg): x forward along the drill -> down and aft
out = {}
a = M("drill_leg_L_auger"); pos = np.array(parts["drill_leg_L"]["pos"], float)
W = a.vertices @ R.T + pos
tip = W[W[:, 2].argmin()]
out["tip_xz"] = tip[[0, 2]].round(2).tolist(); out["depth_mm"] = round(ZG - W[:, 2].min(), 2); out["drill_axis_y"] = round(float(pos[1]), 2)
L = float(a.bounds[1, 0]); s0 = (pos[2] - ZG) / s                       # distance pivot -> ground along the axis
out["pivot_to_tip"] = round(L, 2); out["embedded_along_axis"] = round(L - s0, 2); out["entry_x"] = round(pos[0] + s0 * c, 2)
prof = []
ang = np.linspace(0, 2 * math.pi, 144, endpoint=False)
for x in np.arange(L - 0.5, 8.7, -1.0):
    o = np.c_[np.full(144, x), 30 * np.cos(ang), 30 * np.sin(ang)]; d = np.c_[np.zeros(144), -np.cos(ang), -np.sin(ang)]
    loc, _, _ = a.ray.intersects_location(o, d, multiple_hits=False); r = np.hypot(loc[:, 1], loc[:, 2])
    prof.append([round(L - x, 2), round(float(r.max()), 2), round(float(np.percentile(r, 2)), 2)])
out["profile_from_tip__crest_r__core_r"] = prof
cr = a.vertices; r = np.hypot(cr[:, 1], cr[:, 2])                      # pitch: crest stations along one meridian
m = (r > 7.9) & (cr[:, 0] > 48) & (cr[:, 0] < 87); phi = np.arctan2(cr[m, 2], cr[m, 1]); xs = np.sort(cr[m, 0][np.abs(phi) < 0.08])
g = np.split(xs, np.where(np.diff(xs) > 3)[0] + 1); out["pitch_mm"] = np.diff([q.mean() for q in g]).round(2).tolist()
low = {}
for n, p in parts.items():
    if p.get("group") == "legs" or not os.path.exists(f"{O}/{n}.npz") or n in ("tow_line",): continue
    try: v = M(n).vertices + np.array(p["pos"], float)
    except Exception: continue
    q = v[v[:, 2] < ZG + 0.6]
    if len(q): low[n] = [round(float(v[:, 2].min()), 2), round(float(q[:, 0].min()), 1), round(float(q[:, 0].max()), 1), round(float(np.abs(q[:, 1]).max()), 1)]
out["belly_contact__zmin_xmin_xmax_ymax"] = low
hub = []                                                                # does the thick hub (r 9.35) reach the ground?
for deg in (49.75, 55, 60, 65, 70):
    t = math.radians(deg); hub.append([deg, round(L * math.sin(t) - (pos[2] - ZG), 1), round(36.7 * math.sin(t) + 9.35 * math.cos(t) - (pos[2] - ZG), 1)])
out["angle__depth__hub_corner_below_ground"] = hub
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "geom.json"), "w"), indent=0)
print({k: v for k, v in out.items() if not k.startswith("profile")})
