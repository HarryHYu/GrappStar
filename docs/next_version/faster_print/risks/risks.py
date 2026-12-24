"""How firmly does every piece of the zip hold on the bed, and which roll, nozzle and plate does every file ask for?   python risks.py      (BAMBU_STUDIO, BAMBU_WORK as in ../make_plates.py)
Hold: the sideways push in N at the top of a piece that loads the edge of its foot (brim counted) with 0.1 MPa. Only for comparing pieces: how well plastic sticks is not known. Writes risks.json. All CALCULATED."""
import sys, os, json, zipfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "../attack"), os.path.join(H, "../doctor")]
import numpy as np, manifold3d as m3, trimesh; import attack as A; from attack import R, ROOT; import print_these_next as B; import doctor as D
import xml.etree.ElementTree as ET
KEYS = ("curr_bed_type", "filament_settings_id", "filament_type", "filament_colour", "filament_map", "filament_map_mode", "nozzle_diameter", "extruder_nozzle_volume_type", "nozzle_volume_type", "nozzle_type", "default_nozzle_volume_type", "print_extruder_id", "printer_extruder_id", "printer_extruder_variant",
        "nozzle_temperature_initial_layer", "nozzle_temperature", "textured_plate_temp_initial_layer", "textured_plate_temp", "hot_plate_temp", "cool_plate_temp", "supertack_plate_temp", "eng_plate_temp", "chamber_temperatures", "activate_chamber_temp_control", "enable_prime_tower",
        "initial_layer_print_height", "initial_layer_speed", "seam_position", "temperature_vitrification", "slow_down_layer_time", "auxiliary_fan", "brim_object_gap")
def mod(c):          # weakest section modulus of the footprint, mm3
    best = 1e9
    P = [np.asarray(p) for p in c.to_polygons()]; a = 0; s = np.zeros(2); I = np.zeros((2, 2))
    for p in P:
        q = np.roll(p, -1, 0); k = p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]; a += k.sum()/2; s += ((p+q)*k[:, None]).sum(0)/6
        I[0, 0] += ((p[:, 0]**2+p[:, 0]*q[:, 0]+q[:, 0]**2)*k).sum()/12; I[1, 1] += ((p[:, 1]**2+p[:, 1]*q[:, 1]+q[:, 1]**2)*k).sum()/12; I[0, 1] += ((p[:, 0]*q[:, 1]+2*p[:, 0]*p[:, 1]+2*q[:, 0]*q[:, 1]+q[:, 0]*p[:, 1])*k).sum()/24
    s /= a; I[1, 0] = I[0, 1]; I -= a*np.outer(s, s); X = np.vstack(P) - s
    for t in np.radians(np.arange(0, 180, 5)): u = np.array([np.cos(t), np.sin(t)]); best = min(best, (u @ I @ u)/np.abs(X @ u).max())
    return best
def one(p):
    f = B.file(p); z = zipfile.ZipFile(f); c = json.loads(z.read("Metadata/project_settings.config")); out = dict(tag=p["tag"], file=p["file"], minutes=p["minutes"], settings={k: c.get(k) for k in KEYS if k in c}, parts={}); E = 4300. if "PPA" in p["plastic"] else 60. if "TPU" in p["plastic"] else 2500.
    ms = ET.fromstring(z.read("Metadata/model_settings.config")); own = {next((m.get("value") for m in o.findall("metadata") if m.get("key") == "name"), "?"): {m.get("key"): m.get("value") for m in o.findall("metadata") if m.get("key")} for o in ms.iter("object")}
    out["extruders"] = sorted({q.get("extruder") for q in own.values()}); out["plate"] = {m.get("key"): m.get("value") for m in ms.find("plate").findall("metadata")}
    for n, v, t in R.read(f):
        T = trimesh.Trimesh(v, t, process=True); M = m3.Manifold(m3.Mesh(np.asarray(T.vertices, np.float32), np.asarray(T.faces, np.uint32))); lo, hi = v.min(0), v.max(0); s = M.slice(lo[2]+.1); h = float(hi[2]-lo[2]); q = own.get(n, {})
        kind = q.get("brim_type", c["brim_type"]); w = 0 if kind == "no_brim" else float(q.get("brim_width", c["brim_width"])); b = s.offset(w) if w else s; wid = min(np.ptp(np.vstack([np.asarray(p) for p in s.to_polygons()]) @ np.array([np.cos(a), np.sin(a)])) for a in np.radians(np.arange(0, 180, 5)))
        out["parts"][n] = dict(high=round(h, 1), foot_mm2=round(s.area(), 1), narrow=round(float(wid), 1), brim=w, hold_N=round(float(.1*mod(b)/h), 2), hold_without_brim_N=round(float(.1*mod(s)/h), 2), top_moves_mm=round(float(D.bend(M, lo, hi, E)), 2) if h > 25 else 0, neck_mm2=round(min(M.slice(lo[2]+z).area() for z in np.arange(.3, h*.9, max(.5, h/60))), 1))
    return out
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    P = json.load(open(B.OUT + "/list.json"))["plates"]
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(one, P))
    json.dump(r, open(H + "/risks.json", "w"), indent=1)
    for q in r:
        n = min(q["parts"], key=lambda k: q["parts"][k]["hold_N"]); print(q["tag"], q["minutes"], "min | weakest hold:", n, q["parts"][n], "| most bending:", max((v["top_moves_mm"], k) for k, v in q["parts"].items()))
    base = r[0]["settings"]; print(json.dumps(base, indent=0)[:2600])
    for q in r: print(q["tag"], q["extruders"], q["plate"], {k: v for k, v in q["settings"].items() if v != base.get(k)})
