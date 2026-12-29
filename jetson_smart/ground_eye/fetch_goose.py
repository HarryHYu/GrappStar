"""Fetch a random part of GOOSE (CC BY-SA 4.0) and keep it small: 512 px pictures and 4-class masks.
python fetch_goose.py goose_2d_train.zip train 1300 OUT"""
import sys, io, json, random, os, re
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from rzip import open_zip
SOFT, GRASS, HARD, UNK, IGN = 0, 1, 2, 3, 255
MAP = {"soil": SOFT, "low_grass": GRASS, "high_grass": GRASS, "crops": GRASS,
       **{k: HARD for k in "gravel cobble rock asphalt sidewalk bikeway road_marking pedestrian_crossing curb rail_track debris".split()},
       "undefined": IGN, "outlier": IGN, "ego_vehicle": IGN}
BASE = "https://goose-dataset.de/storage/"
def main(zipname, split, n, out, seed=0, workers=8, exclude=()):
    os.makedirs(out, exist_ok=True)
    r, z = open_zip(BASE + zipname); names = z.namelist()
    csv = [x for x in names if x.endswith("mapping.csv")][0]
    lut = np.full(256, UNK, np.uint8); lut[255] = IGN
    for line in z.read(csv).decode().split()[1:]:
        p = line.split(","); lut[int(p[1])] = MAP.get(p[0], UNK)
    lab = {}
    for x in names:
        if "labels/" in x and x.endswith("_labelids.png"): lab[x.split("/")[-1][:-13]] = x
    pairs = []
    for x in sorted(names):
        if "images/" in x and x.endswith(".png") and not x.endswith("_nir.png"):
            key = re.sub(r"_[a-z]+(_[a-z]+)?_vis\.png$|_camera_[a-z_]+\.png$|_(windshield|front|realsense)[a-z_]*\.png$", "", x.split("/")[-1])
            ses = x.split('/')[-2]
            if key in lab and ses not in exclude: pairs.append((x, lab[key]))
    random.Random(seed).shuffle(pairs); pairs = pairs[:n]
    print(zipname, "pairs chosen", len(pairs), flush=True)
    infos = {x: z.getinfo(x) for p in pairs for x in p}
    import zipfile, threading
    loc = threading.local()
    def get(name):
        if not hasattr(loc, "r"):
            from rzip import Remote
            loc.r = Remote(BASE + zipname)
        i = infos[name]; f = loc.r
        f.seek(i.header_offset); h = f._get(f"bytes={i.header_offset}-{i.header_offset + 29}")[0]
        start = i.header_offset + 30 + int.from_bytes(h[26:28], "little") + int.from_bytes(h[28:30], "little")
        d = f._get(f"bytes={start}-{start + i.compress_size - 1}")[0]
        if i.compress_type == 8:
            import zlib; d = zlib.decompress(d, -15)
        return Image.open(io.BytesIO(d))
    done = [0]
    def one(p):
        stem = p[0].split("/")[-1][:-4]
        if os.path.exists(f"{out}/{stem}.png"): return
        try:
            im = get(p[0]).convert("RGB"); m = np.array(get(p[1]))
            if m.ndim == 3: m = m[..., 0]
            s = 512 / max(im.size); size = (round(im.width * s), round(im.height * s))
            im.resize(size, Image.LANCZOS).save(f"{out}/{stem}.jpg", quality=92)
            Image.fromarray(lut[m]).resize(size, Image.NEAREST).save(f"{out}/{stem}.png")
        except Exception as e:
            print("skip", stem, type(e).__name__, e, flush=True); return
        done[0] += 1
        if done[0] % 100 == 0: print(done[0], flush=True)
    with ThreadPoolExecutor(workers) as ex: list(ex.map(one, pairs))
    print("DONE", done[0], flush=True)
VAL_SESSIONS = "2022-07-22_flight 2022-08-30_siegertsbrunn_feldwege 2022-09-21_garching_uebungsplatz_2 2022-12-07_aying_hills 2023-01-20_aying_mangfall_2 2023-03-03_garching_2 2023-05-15_neubiberg_rain 2023-05-17_neubiberg_sunny".split()
EX_VAL_SESSIONS = "alice_scenario02 alice_scenario06 alice_scenario08 spot_scenario03 spot_scenario07 spot_scenario08".split()      # gooseEx
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], exclude=(EX_VAL_SESSIONS if sys.argv[1].startswith("gooseEx") else VAL_SESSIONS) if sys.argv[2] == "train" else ())
