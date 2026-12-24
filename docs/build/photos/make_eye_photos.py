"""Three INVENTED phone photos of the filled page EYE_TEST (webcam as a ruler).   python3 docs/build/photos/make_eye_photos.py FOLDER
The pen, the phone and the tricks come from make_photos.py. truth.json holds the numbers, never shown on a picture. FOLDER must lie outside the project."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_photos as M
PDF = os.path.join(M.ROOT, "docs/build/EYE_TEST.pdf")
NEED = (5, 3, 3, 4, 2, 3, 3, 3)                                   # round 4: three pushes and the light


def fill(V, seed, day, height, w=1.25, **ink):
    """V: {round: [text or (text, trick, ...)]}. S behind a text: thought STUCK"""
    f = M.Form("eye", PDF, 0, seed, w=w, **ink); all_ = sorted([q for q in f.w if set(q[4]) == {"_"} and len(q[4]) == 4], key=lambda q: (round(q[1] / 5), q[0])); assert len(all_) == sum(NEED), len(all_)
    i = 0
    for r, n in enumerate(NEED, 1):
        for k in range(n):
            u, v = all_[i], (V.get(r) or [None] * n)[k]; i += 1; key = f"round {r} " + ("light" if r == 4 and k == 3 else f"push {k + 1}")
            if v is None: f.T[key] = dict(value=None, ask=None); continue
            text, *how = v if isinstance(v, tuple) else (v,); s = text.endswith("S"); t = text.rstrip("S"); trick = how[0] if how else None
            if trick == "crossed": x = f.p.write(u[0] + 1, u[3] - 2.5, how[1], 7); f.p.cross(u[0] + 1, x, u[3] - 2.5, 7); f.p.write(u[0] + 3, u[3] - 9.5, t, 7)
            else: x = f.p.write(u[0] + 1, u[3] - 2.5, t, 7.5)
            if s: f.p.write((u[2] if trick == "crossed" else x) + .5, u[3] - 2.5, "S", 7)
            f.T[key] = dict(value=t, stuck=s, ask=trick if trick and trick != "crossed" else None)
    d = [w for w in f.w if set(w[4]) == {"_"} and len(w[4]) > 6]; f.p.write(d[0][0] + 3, d[0][3] - 3, day, 9); f.p.write(d[1][0] + 3, d[1][3] - 3, height, 9); f.T["day"], f.T["lens height"] = dict(value=day, ask=None), dict(value=height, ask=None)
    return f


def main(out):
    out = os.path.abspath(out); assert not out.startswith(M.ROOT + os.sep), "outside the project, please"; os.makedirs(out, exist_ok=True)
    A = fill({1: ["31.7", "32.1", "31.1", "33.4", "32.7"], 2: ["31.9", "33.0", "32.2S"], 3: ["34.1S", "29.7S", "35.0S"], 4: ["0.0", "0.0", "4.7", "17"], 5: ["0.1", "0.2"]}, 11, "26.12.", "20.0")
    B = fill({1: ["27.1", "28.7", ("29.4", "crossed", "24.9"), "27.7", "28.1"], 2: ["27.0", "28.8", "26.1"], 3: ["21.7S", "25.S", "11.7S"], 4: ["0", "0", "0", "71"], 5: ["0.0", "0.1"], 6: ["28.0", "27.1", "19.7"], 7: ["11.1", "17.4", "0"], 8: ["28.8", "29.1", "27.7"]}, 12, "27.12.", "20.4", w=1.1)
    C = fill({1: ["33.5", "31.4", "34.5", "33.8", ("35.1", "under the thumb")], 2: ["34.0", "33.1", None], 3: ["37.5S", "315S", "32.6S"], 4: ["3.8", "0", "0", "11"], 5: ["0.3", "0.1"]}, 13, "28.12.", "19.5", ink=(30, 30, 34), w=1.4); C.T["round 2 push 3"]["ask"] = "empty box beside filled ones"; C.T["round 3 push 2"]["ask"] = "315: no point, ten times its neighbours"
    fifth = sorted([w for w in C.w if w[4] == "____"], key=lambda w: (round(w[1] / 5), w[0]))[4]; T = {}
    for n, f, a, b, sh, fi in ((201, A, 6, 1.1, (.6, .3, .5), None), (202, B, -13, 1.5, (2.2, .45, -.1), None), (203, C, 9, 1.6, (1.1, .4, .6), ((fifth[0] + fifth[2]) / 2 + 2, (fifth[1] + fifth[3]) / 2, .1))):
        M.photo(f.im, n, a, b, sh, fi).save(f"{out}/INVENTED_photo_{n}.jpg", quality=82); T[n] = f.T
    json.dump(T, open(f"{out}/truth.json", "w"), indent=1); print(out, {k: len(v) for k, v in T.items()})


if __name__ == "__main__": main(sys.argv[1])
