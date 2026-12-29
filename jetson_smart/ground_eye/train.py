"""Train the ground network.  python train.py --data DIR [DIR ...] --minutes 60 --out ground.pt
A data folder holds name.jpg + name.png pairs; the png holds 0 soft soil or sand, 1 grass, 2 stones or hard
ground, 3 unknown, 255 not counted."""
import argparse, glob, os, random, time, math
import numpy as np, torch, torch.nn.functional as F
from PIL import Image, ImageEnhance, ImageFilter
from net import build, MEAN, STD
CW, CH = 384, 224
class Pairs(torch.utils.data.IterableDataset):
    def __init__(s, items): s.items = items
    def __iter__(s):
        info = torch.utils.data.get_worker_info(); rng = random.Random(info.seed if info else 1)
        while True:
            im, m = rng.choice(s.items)
            k = max(CW / im.width, CH / im.height) * rng.uniform(1.0, 1.9)
            size = (max(CW, int(im.width * k * rng.uniform(0.9, 1.1))), max(CH, int(im.height * k)))
            a, b = im.resize(size, Image.BILINEAR), m.resize(size, Image.NEAREST)
            x0 = rng.randint(0, a.width - CW); y0 = max(rng.randint(0, a.height - CH), rng.randint(0, a.height - CH))
            a, b = a.crop((x0, y0, x0 + CW, y0 + CH)), b.crop((x0, y0, x0 + CW, y0 + CH))
            if rng.random() < 0.5: a, b = a.transpose(0), b.transpose(0)
            for e in (ImageEnhance.Brightness, ImageEnhance.Contrast, ImageEnhance.Color):
                a = e(a).enhance(rng.uniform(0.6, 1.4))
            if rng.random() < 0.3: a = a.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.6)))
            x = np.asarray(a, np.float32) / 255 * np.array([rng.uniform(0.9, 1.1) for _ in range(3)], np.float32)
            x = (x - np.array(MEAN, np.float32)) / np.array(STD, np.float32)
            yield torch.from_numpy(x.transpose(2, 0, 1).copy()).float(), torch.from_numpy(np.array(b, np.int64))
def load(folders, weight=None):
    items = []
    for d in folders:
        for p in sorted(glob.glob(os.path.join(d, "*.png"))):
            j = p[:-4] + ".jpg"
            if os.path.exists(j):
                items.append((Image.open(j).convert("RGB"), Image.open(p).copy()))
    return items
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data", nargs="+", required=True); ap.add_argument("--minutes", type=float, default=60)
    ap.add_argument("--out", default="ground.pt"); ap.add_argument("--batch", type=int, default=12); ap.add_argument("--resume")
    ap.add_argument("--lr", type=float, default=2e-3)
    o = ap.parse_args(); torch.manual_seed(0); torch.set_num_threads(3)
    items = load(o.data); print("pictures", len(items), flush=True)
    count = np.zeros(4)
    for _, m in items:
        a = np.asarray(m); count += np.bincount(a[a < 4], minlength=4)
    w = torch.tensor((count.sum() / (4 * count + 1)) ** 0.5, dtype=torch.float32); print("pixel share", (count / count.sum()).round(3), "weights", w.numpy().round(2), flush=True)
    net = build(pretrained=not o.resume)
    if o.resume: net.load_state_dict(torch.load(o.resume))
    net.train()
    opt = torch.optim.AdamW([{"params": net.backbone.parameters(), "lr": o.lr * 0.25}, {"params": net.classifier.parameters(), "lr": o.lr}], weight_decay=0.02)
    base = [g["lr"] for g in opt.param_groups]
    dl = iter(torch.utils.data.DataLoader(Pairs(items), batch_size=o.batch, num_workers=1, prefetch_factor=4))
    t0 = time.time(); it = 0; run = 0.0
    while True:
        frac = (time.time() - t0) / (o.minutes * 60)
        if frac >= 1: break
        for g, l in zip(opt.param_groups, base): g["lr"] = l * min(1.0, (it + 1) / 60) * (1 - frac) ** 0.9
        x, y = next(dl)
        out = net(x)["out"]
        ce = F.cross_entropy(out, y, weight=w, ignore_index=255)
        p = out.softmax(1); v = (y != 255).unsqueeze(1); t = F.one_hot(y.clamp(0, 3), 4).permute(0, 3, 1, 2) * v
        dice = 1 - ((2 * (p * t).sum((0, 2, 3)) + 1) / ((p * v).sum((0, 2, 3)) + t.sum((0, 2, 3)) + 1)).mean()
        loss = ce + 0.5 * dice
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); it += 1; run += loss.item()
        if it % 50 == 0:
            print(f"it {it} loss {run / 50:.3f} min {(time.time() - t0) / 60:.1f}", flush=True); run = 0.0
            torch.save(net.state_dict(), o.out)
    torch.save(net.state_dict(), o.out); print("DONE", it, flush=True)
if __name__ == "__main__": main()
