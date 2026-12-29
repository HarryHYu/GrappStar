"""Teaches ground_net.py and sets how sure it must be before it says soft.

    python train_ground.py SQUARES       SQUARES = the folder that squares.py wrote

Taught on: goose (all drives but HELD) and coco_train. The sureness is set on: the HELD drives of goose and the even photos of coco_val.
gooseex is never read here: it is what count_ground.py counts."""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground_net as G                                                           # noqa: E402

HELD = ("2023-05-17_neubiberg_sunny", "2022-07-22_flight")     # goose drives not taught, for setting the numbers
CLASS = {1: 0, 2: 1, 3: 2, 4: 2}                                # earth/sand, grass, stone and hard floor together


def patch_features(pic):
    """one 64 x 64 square, laid mirrored around itself, the numbers of the one in the middle"""
    two = np.vstack([np.hstack([pic[::-1, ::-1], pic[::-1], pic[::-1, ::-1]]), np.hstack([pic[:, ::-1], pic, pic[:, ::-1]]),
                     np.hstack([pic[::-1, ::-1], pic[::-1], pic[::-1, ::-1]])])
    return G.cell_features(np.ascontiguousarray(two), [(1, 1)])[0]


def load(folder, name, keep=lambda tag: True):
    d = np.load(os.path.join(folder, name + ".npz"))
    sel = [i for i, t in enumerate(d["tag"]) if keep(str(t))]
    return d["pics"][sel], d["kind"][sel]


def numbers(pics, kinds, augment, rng):
    X, Y = [], []
    for p, k in zip(pics, kinds):
        copies = [p]
        if augment:                                             # other light, seen from the other side, a little unsharp
            q = np.clip(p[:, ::-1] * rng.uniform(0.6, 1.25) * rng.uniform(0.9, 1.1, 3), 0, 255).astype(np.uint8)
            copies.append(cv2.GaussianBlur(q, (0, 0), rng.uniform(0.3, 1.0)))
        for c in copies:
            X.append(patch_features(c))
            Y.append(CLASS[int(k)])
    return np.stack(X), np.array(Y)


def train(X, Y, hidden=48, epochs=60, seed=1):
    rng = np.random.default_rng(seed)
    mean, std = X.mean(0), X.std(0) + 1e-3
    H = ((X - mean) / std).astype(np.float32)
    weight = (len(Y) / (3 * np.bincount(Y, minlength=3)))[Y].astype(np.float32)
    p = [rng.normal(0, 1 / np.sqrt(H.shape[1]), (H.shape[1], hidden)).astype(np.float32), np.zeros(hidden, np.float32),
         rng.normal(0, 1 / np.sqrt(hidden), (hidden, 3)).astype(np.float32), np.zeros(3, np.float32)]
    m, v, t = [0 * a for a in p], [0 * a for a in p], 0
    for _ in range(epochs):
        order = rng.permutation(len(Y))
        for s in range(0, len(Y), 128):
            i = order[s:s + 128]
            x = H[i] * (rng.random(H[i].shape) > 0.3) / 0.7                  # leave numbers out at random: less learning by heart
            a = x @ p[0] + p[1]
            h = np.maximum(a, 0)
            z = h @ p[2] + p[3]
            q = np.exp(z - z.max(1, keepdims=True))
            q /= q.sum(1, keepdims=True)
            dz = (q - np.eye(3)[Y[i]]) * weight[i, None] / len(i)
            dh = (dz @ p[2].T) * (a > 0)
            g = [x.T @ dh + 3e-3 * p[0], dh.sum(0), h.T @ dz + 3e-3 * p[2], dz.sum(0)]
            t += 1
            for k in range(4):
                m[k] = 0.9 * m[k] + 0.1 * g[k]
                v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
                p[k] = (p[k] - 2e-3 * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8)).astype(np.float32)
    return {"mean": mean, "std": std, "w1": p[0], "b1": p[1], "w2": p[2], "b2": p[3]}


def at(model, X, kinds, T):
    s = G.shares(model, X)
    soft = (s[:, 0] >= T) & (s[:, 2] < 0.6) & (s[:, 1] < 0.5)
    hard = np.isin(kinds, (3, 4))
    return (soft & (kinds == 1)).sum() / max((kinds == 1).sum(), 1), (soft & hard).sum() / max(hard.sum(), 1)


def main(folder):
    rng = np.random.default_rng(3)
    a, b = load(folder, "goose", lambda t: t not in HELD), load(folder, "coco_train")
    X, Y = numbers(np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1]]), True, rng)
    held = {"goose held": load(folder, "goose", lambda t: t in HELD), "coco tune": load(folder, "coco_val", lambda t: t == "tune")}
    tune = {n: (np.stack([patch_features(p) for p in pics]), kinds) for n, (pics, kinds) in held.items()}
    TX = np.concatenate([x for x, _ in tune.values()])
    TK = np.concatenate([k for _, k in tune.values()])
    print("taught on", len(Y), "rows; setting on", len(TK), flush=True)
    n_cnn = X.shape[1] - 54
    for name, use in (("colour numbers only", slice(n_cnn, None)), ("detector numbers only", slice(0, n_cnn)), ("both", slice(None))):
        model = train(X[:, use], Y)
        for T in (0.6, 0.8, 0.9, 0.95):
            f, bad = at(model, TX[:, use], TK, T)
            print("%-22s sure %.2f: earth/sand called soft %4.1f of 100, stone/hard called soft %4.1f of 100" % (name, T, 100 * f, 100 * bad))
    model = train(X, Y)
    # as sure as needed so that at most 2 of 100 stones or floors are called soft on EACH of the two setting sources
    T = next((T for T in np.arange(0.50, 0.996, 0.005) if all(at(model, x, k, T)[1] <= 0.02 for x, k in tune.values())), 0.995)
    model["sure"] = np.array([T, 0.5, 0.6], np.float32)
    np.savez_compressed(G.MODEL, **model)
    for n, (x, k) in tune.items():
        print("setting, %-11s at %.3f: earth/sand called soft %4.1f, stone/hard called soft %4.1f of 100" % ((n, T) + tuple(100 * v for v in at(model, x, k, T))))
    print(os.path.getsize(G.MODEL) // 1000, "kB")


if __name__ == "__main__":
    main(sys.argv[1])
