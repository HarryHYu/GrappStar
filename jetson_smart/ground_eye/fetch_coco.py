"""Pick ground pictures from COCO-Stuff (masks) whose photo licence allows reuse (CC BY, CC BY-SA, no known
restrictions, US government), fetch only those, keep 512 px pictures and 4-class masks.
python fetch_coco.py stuffthingmaps_trainval2017.zip coco_lic.json train 1400 OUT"""
import io, json, os, sys, zipfile, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
SOFT, GRASS, HARD, UNK, IGN = 0, 1, 2, 3, 255
ID = {"dirt": 111, "sand": 154, "mud": 136, "grass": 124, "gravel": 125, "pavement": 140, "road": 149, "rock": 150,
      "stone": 162, "platform": 144, "floor-stone": 116, "railroad": 147, "ground-other": 126, "playingfield": 145, "hill": 127}
lut = np.full(256, UNK, np.uint8); lut[255] = IGN                     # mask value = COCO-Stuff id - 1
for k in ("dirt", "sand", "mud"): lut[ID[k] - 1] = SOFT
lut[ID["grass"] - 1] = GRASS
for k in ("gravel", "pavement", "road", "rock", "stone", "platform", "floor-stone", "railroad"): lut[ID[k] - 1] = HARD
for k in ("ground-other", "playingfield", "hill"): lut[ID[k] - 1] = IGN
OK = {4, 5, 7, 8}
def licences(path):
    """Which licence each COCO photo has, read out of the annotation zip on the server."""
    from rzip import open_zip
    r, z = open_zip("https://s3.amazonaws.com/images.cocodataset.org/annotations/annotations_trainval2017.zip")
    json.dump({n: {i["id"]: i["license"] for i in json.loads(z.read(f"annotations/captions_{n}2017.json"))["images"]} for n in ("train", "val")}, open(path, "w"))
def main(stuff, licfile, split, n, out):
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(licfile): licences(licfile)
    lic = json.load(open(licfile))[split]; z = zipfile.ZipFile(stuff); picks = []
    for name in z.namelist():
        if not (name.startswith(split + "2017/") and name.endswith(".png")): continue
        i = int(name.split("/")[-1][:-4])
        if lic.get(str(i)) not in OK: continue
        a = np.array(Image.open(io.BytesIO(z.read(name))))
        low = a[a.shape[0] // 2:]                                       # it must be ground: look at the lower half
        m = lut[low]; soft, grass, hard = (m == SOFT).mean(), (m == GRASS).mean(), (m == HARD).mean()
        if soft + grass + hard < 0.35: continue
        picks.append((0 if (low == ID["sand"] - 1).mean() > 0.2 else 1 if soft > 0.15 else 2, (i * 7919) % 100003, i, name))
    picks.sort()
    kinds = [[p for p in picks if p[0] == k] for k in range(3)]
    print(split, "usable: sand", len(kinds[0]), "soil", len(kinds[1]), "grass/hard", len(kinds[2]), flush=True)
    take = kinds[0][: n * 4 // 10] + kinds[1][: n * 3 // 10]; take += kinds[2][: n - len(take)]
    def one(p):
        i, name = p[2], p[3]
        if os.path.exists(f"{out}/{i:012d}.png"): return
        for k in range(4):
            try:
                q = f"https://s3.amazonaws.com/images.cocodataset.org/{split}2017/{i:012d}.jpg"
                d = urllib.request.urlopen(q, timeout=60).read(); break
            except Exception:
                time.sleep(2 * (k + 1))
        else: return
        im = Image.open(io.BytesIO(d)).convert("RGB"); s = 512 / max(im.size); size = (round(im.width * s), round(im.height * s))
        im.resize(size, Image.LANCZOS).save(f"{out}/{i:012d}.jpg", quality=92)
        with zipfile.ZipFile(stuff) as zz: a = np.array(Image.open(io.BytesIO(zz.read(name))))
        Image.fromarray(lut[a]).resize(size, Image.NEAREST).save(f"{out}/{i:012d}.png")
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, take))
    print("DONE", len(take), flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
