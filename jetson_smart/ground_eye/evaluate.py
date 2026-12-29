"""Measure the ONNX network on pictures it has never seen.
  python evaluate.py --model ground_eye.onnx --set name=folder [name=folder ...] --out results [--sheets name,name]"""
import argparse, glob, json, os, time, platform
import numpy as np, cv2
import ground_eye as ge

SHORT = ["soft", "grass", "hard", "unknown"]
def truth(path):
    return cv2.resize(cv2.imread(path, cv2.IMREAD_GRAYSCALE), (ge.W, ge.H), interpolation=cv2.INTER_NEAREST)
def tile(img, t, c):
    def lay(lab):
        col = np.zeros((ge.H, ge.W, 3), np.uint8); col[:] = (0, 0, 0)
        col[lab < 4] = ge.COLOURS[lab[lab < 4]]
        return cv2.addWeighted(img, 0.45, col, 0.55, 0)
    a = [img, lay(t), lay(c)]
    a = [cv2.resize(v, (320, 183), interpolation=cv2.INTER_AREA) for v in a]
    return np.hstack([a[0], np.full((183, 4, 3), 255, np.uint8), a[1], np.full((183, 4, 3), 255, np.uint8), a[2]])
def sheet(rows, path, title):
    tiles = []
    for img, t, c, text in rows:
        im = tile(img, t, c)
        cv2.putText(im, text, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(im, text, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
        tiles += [im, np.full((5, im.shape[1], 3), 255, np.uint8)]
    head = np.full((40, tiles[0].shape[1], 3), 255, np.uint8)
    cv2.putText(head, title, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(head, "photo | what people marked | what the network says.  orange soft, green grass, red stones/hard, grey unknown, black not counted", (6, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(path, np.vstack([head] + tiles), [cv2.IMWRITE_JPEG_QUALITY, 82])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--set", nargs="+", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--sheets", default="")
    o = ap.parse_args(); os.makedirs(o.out, exist_ok=True)
    net = ge.Net(o.model); res = {}; pool = []
    for spec in o.set:
        name, folder = spec.split("=", 1)
        files = [p for p in sorted(glob.glob(os.path.join(folder, "*.png"))) if os.path.exists(p[:-4] + ".jpg")]
        cm = np.zeros((4, 4), np.int64); spots = dict(pictures=len(files), spots=0, mostly_soft=0, with_hard=0, soft_share=0.0)
        for p in files:
            img = cv2.imread(p[:-4] + ".jpg"); prob = net(img); c = ge.classes(prob); t = truth(p)
            v = t < 4
            here = np.bincount(t[v].astype(int) * 4 + c[v], minlength=16).reshape(4, 4); cm += here
            m = ge.ground_map(prob, 0.5, 10.0, 73.0, img.shape[1] / img.shape[0]); spot, _ = ge.best_spot(m)
            if spot:
                X, Z = np.meshgrid(m["x"], m["z"]); d2 = (X - spot["x"]) ** 2 + (Z - spot["z"]) ** 2
                disc = (d2 <= 0.3 ** 2) & m["seen"]; ring = (d2 <= 0.6 ** 2) & m["seen"]
                td = t[m["v"][disc], m["u"][disc]]; tr = t[m["v"][ring], m["u"][ring]]
                if (td < 4).any():
                    s = (td[td < 4] == 0).mean(); spots["spots"] += 1; spots["soft_share"] += float(s)
                    spots["mostly_soft"] += int(s >= 0.75); spots["with_hard"] += int((tr == 2).mean() > 0.02)
            n = max(v.sum(), 1)
            bad = ((t == 2) & (c == 0)).sum() / (ge.W * ge.H)
            pool.append(dict(set=name, path=p, bad=float(bad), wrong=float((c[v] != t[v]).sum() / n), counted=float(v.mean())))
        rec = np.diag(cm) / np.maximum(cm.sum(1), 1); pre = np.diag(cm) / np.maximum(cm.sum(0), 1)
        iou = np.diag(cm) / np.maximum(cm.sum(1) + cm.sum(0) - np.diag(cm), 1)
        spots["soft_share"] = spots["soft_share"] / max(spots["spots"], 1)
        res[name] = dict(pictures=len(files), pixel_accuracy=float(np.diag(cm).sum() / cm.sum()), share_of_each_class=(cm.sum(1) / cm.sum()).tolist(),
                         found_of_each_class=rec.tolist(), right_when_it_says=pre.tolist(), iou=iou.tolist(), mean_iou=float(iou.mean()),
                         confusion_rows_truth_percent=(100 * cm / np.maximum(cm.sum(1, keepdims=True), 1)).round(1).tolist(), spot_rule=spots)
        print(name, json.dumps(res[name]), flush=True)
    img = cv2.imread(pool[0]["path"][:-4] + ".jpg")
    speed = {}
    for k in range(3): net(img)
    ts = []
    for k in range(30):
        t0 = time.time(); net(img); ts.append(time.time() - t0)
    speed["this_machine_ms"] = round(1000 * float(np.median(ts)), 1); speed["engine"] = "onnxruntime" if net.ort else "opencv dnn"
    speed["processor"] = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.machine()); speed["cores"] = os.cpu_count()
    if net.ort:
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = 1
        one = ort.InferenceSession(o.model, so, providers=["CPUExecutionProvider"])
        x = np.zeros((1, 3, ge.H, ge.W), np.float32); one.run(None, {one.get_inputs()[0].name: x}); ts = []
        for k in range(20):
            t0 = time.time(); one.run(None, {one.get_inputs()[0].name: x}); ts.append(time.time() - t0)
        speed["one_core_ms"] = round(1000 * float(np.median(ts)), 1)
    res["speed"] = speed; print("speed", speed)
    json.dump(res, open(os.path.join(o.out, "numbers.json"), "w"), indent=1)
    keep = [s for s in o.sheets.split(",") if s]
    if keep:
        cand = [r for r in pool if r["set"] in keep and r["counted"] > 0.5]
        def rows(items, label):
            out = []
            for r in items:
                img = cv2.resize(cv2.imread(r["path"][:-4] + ".jpg"), (ge.W, ge.H), interpolation=cv2.INTER_AREA)
                out.append((img, truth(r["path"]), ge.classes(net(cv2.imread(r["path"][:-4] + ".jpg"))), label(r)))
            return out
        rng = np.random.default_rng(1)
        ex = [cand[i] for k in keep for i in rng.choice([i for i, r in enumerate(cand) if r["set"] == k], 12 // len(keep), replace=False)]
        sheet(rows(ex, lambda r: f"{r['set']}: {100 * (1 - r['wrong']):.0f}% right"), os.path.join(o.out, "examples.jpg"), "12 examples, drawn by chance (GOOSE, CC BY-SA 4.0)")
        worst = []; seen = set()
        for key in ("bad", "wrong"):                                   # 6 pictures: stones called soft; 6: most pixels wrong
            for r in sorted(cand, key=lambda r: -r[key]):
                scene = os.path.basename(r["path"]).split("__")[0][:40]
                if r["path"] in seen or sum(os.path.basename(w["path"]).startswith(scene) for w in worst) >= 3: continue
                worst.append(r); seen.add(r["path"])
                if len(worst) >= (6 if key == "bad" else 12): break
        sheet(rows(worst, lambda r: f"{r['set']}: {100 * r['wrong']:.0f}% wrong, stone called soft on {100 * r['bad']:.0f}% of picture"), os.path.join(o.out, "worst.jpg"), "the 12 worst: top 6 stones or hard ground called soft, bottom 6 most pixels wrong (GOOSE, CC BY-SA 4.0)")
if __name__ == "__main__": main()
