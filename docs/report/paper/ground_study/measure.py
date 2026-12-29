"""The new measurements of the note (PLAN.md).  python measure.py spots|squares|curve ...
spots   MODEL name=folder ...                              -> spots.json
squares MODEL SCANNER_DIR WORK                             -> compare.json  (WORK: coco/ann.zip, coco/stuff.zip, goose/gooseex_val.zip)
curve   name=MODEL ... -- name=folder ...                  -> curve.json"""
import glob, json, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "jetson_smart", "ground_eye"))
import ground_eye as ge

def pictures(folder):
    for p in sorted(glob.glob(os.path.join(folder, "*.png"))):
        yield cv2.imread(p[:-4] + ".jpg"), cv2.resize(cv2.imread(p, 0), (ge.W, ge.H), interpolation=cv2.INTER_NEAREST)

def marked_map(t, aspect):
    """the people's marks in the shape of a network answer (not counted -> unknown)"""
    lab = np.where(t < 4, t, 3)
    return ge.ground_map(np.stack([(lab == k).astype(np.float32) for k in range(4)]), 0.5, 10.0, 73.0, aspect)

def on_truth(m, t, spot):
    X, Z = np.meshgrid(m["x"], m["z"]); d2 = (X - spot["x"]) ** 2 + (Z - spot["z"]) ** 2
    disc = (d2 <= 0.09) & m["seen"]; ring = (d2 <= 0.36) & m["seen"]
    td = t[m["v"][disc], m["u"][disc]]
    return bool((td < 4).any() and (td[td < 4] == 0).mean() >= 0.75), bool((t[m["v"][ring], m["u"][ring]] == 2).mean() > 0.02)

def spots(model, sets):
    net = ge.Net(model); res = {}
    for spec in sets:
        name, folder = spec.split("=")
        r = dict(pictures=0, had_a_spot=0, found_when_had=0, given=0, given_really_soft=0, given_near_stone=0)
        for img, t in pictures(folder):
            a = img.shape[1] / img.shape[0]; r["pictures"] += 1
            could, _ = ge.best_spot(marked_map(t, a)); r["had_a_spot"] += bool(could)
            m = ge.ground_map(net(img), 0.5, 10.0, 73.0, a); spot, _ = ge.best_spot(m)
            if spot:
                soft, stone = on_truth(m, t, spot)
                r["given"] += 1; r["given_really_soft"] += soft; r["given_near_stone"] += stone; r["found_when_had"] += bool(could)
        res[name] = r; print(name, r, flush=True)
    json.dump(res, open(os.path.join(HERE, "spots.json"), "w"), indent=1)

def squares(model, scanner, work):
    sys.path.insert(0, scanner)
    import squares as S, count_ground as C, ground_net as G, judge as J
    from ground import CELL_PX
    where = {}; current = {}
    def cut_one(img, lab, ids, rng, most, least=64):          # the scanner's own cutting, but it also remembers where each square was
        out = []
        m = np.isin(lab, ids).astype(np.uint8); m[: int(m.shape[0] * 0.3)] = 0; m = np.pad(m, 1)
        for _ in range(most):
            d = cv2.distanceTransform(m, cv2.DIST_C, 3); top = int(d.max()); side = min(2 * top - 1, int(rng.integers(96, 224)))
            if side < least: break
            ys, xs = np.nonzero(d > side // 2); k = int(rng.integers(len(ys))); y, x = int(ys[k]) - 1 - side // 2, int(xs[k]) - 1 - side // 2
            if y < 0 or x < 0: break
            pic = cv2.resize(img[y:y + side, x:x + side], (S.PX, S.PX), interpolation=cv2.INTER_AREA)
            where[pic.tobytes()] = (img, y, x, side); out.append((pic, side)); m[y + 1:y + side + 1, x + 1:x + side + 1] = 0
        return out
    S.cut_one = cut_one
    net = ge.Net(model)
    ours = {0: 1, 1: 2, 2: 3, 3: 0}                            # our class -> the scanner's (0 do not know, 1 soft, 2 grass, 3 stone)
    def vote(c): return ours[int(np.bincount(c.ravel(), minlength=4).argmax())]
    def alone(pic): return vote(ge.classes(net(pic)))
    seen = {}
    def whole(pic):
        img, y, x, side = where[pic.tobytes()]
        k = id(img)
        if k not in seen: seen[k] = (img, ge.classes(net(img)))
        c = seen[k][1]; h, w = img.shape[:2]
        return vote(c[y * ge.H // h: max((y + side) * ge.H // h, y * ge.H // h + 1), x * ge.W // w: max((x + side) * ge.W // w, x * ge.W // w + 1)])
    here = scanner
    judges = [("small judge", lambda p, j=J.load_network(os.path.join(here, "tiny_net.py")): C.answer(j, p, CELL_PX)),
              ("small judge, --fine", lambda p, j=J.load_network(os.path.join(here, "ground_net.py")): C.answer(j, p, G.PX)),
              ("our network, square only", alone), ("our network, whole photo", whole)]
    res = {}
    for set_name in ("gooseex", "coco_val"):
        caps = {S.SOFT: 200, S.GRASS: 200, S.STONE: 200, S.HARD: 200}; b = S.Box(caps)
        if set_name == "gooseex": S.goose(os.path.join(work, "goose", "gooseex_val.zip"), b, 2, "gooseEx_2d_val/", 6, 48)
        else: S.coco(os.path.join(work, "coco"), b, "val")
        sel = [i for i, t in enumerate(b.tag) if set_name == "gooseex" or t == "test"]
        res[set_name] = dict(squares={S.NAMES[k]: sum(b.kind[i] == k for i in sel) for k in S.NAMES}, judges={})
        for label, f in judges:
            tab = {k: [0, 0, 0, 0] for k in S.NAMES}
            for i in sel: tab[b.kind[i]][f(b.pics[i])] += 1
            res[set_name]["judges"][label] = {S.NAMES[k]: dict(do_not_know=v[0], soft=v[1], grass=v[2], stone=v[3]) for k, v in tab.items()}
            print(set_name, label, {S.NAMES[k]: v for k, v in tab.items()}, flush=True)
    json.dump(res, open(os.path.join(HERE, "compare.json"), "w"), indent=1)

def curve(args):
    cut = args.index("--"); models, sets = args[:cut], args[cut + 1:]; res = {}
    for spec in models:
        label, path = spec.split("="); net = ge.Net(path); res[label] = {}
        for s in sets:
            name, folder = s.split("="); cm = np.zeros((4, 4), np.int64)
            for img, t in pictures(folder):
                c = ge.classes(net(img)); v = t < 4; cm += np.bincount(t[v].astype(int) * 4 + c[v], minlength=16).reshape(4, 4)
            res[label][name] = dict(pixel_accuracy=float(np.diag(cm).sum() / cm.sum()), soft_found=float(cm[0, 0] / max(cm[0].sum(), 1)),
                                    hard_called_soft=float(cm[2, 0] / max(cm[2].sum(), 1)))
            print(label, name, res[label][name], flush=True)
    json.dump(res, open(os.path.join(HERE, "curve.json"), "w"), indent=1)

if __name__ == "__main__":
    what, a = sys.argv[1], sys.argv[2:]
    if what == "spots": spots(a[0], a[1:])
    elif what == "squares": squares(*a)
    else: curve(a)
