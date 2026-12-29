"""Shared by build.py (the page) and ar.py (the files for a real table): colours, which piece belongs to which part, and the thinning."""
import os, sys, json
import numpy as np
import meshoptimizer as mo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parts as PARTS

# colours of the page, by the film's material names: (colour, metalness, roughness, opacity)
C = dict(ppacf=("#23262b", .15, .62), pla_blue=("#2456c9", .05, .45), pla_grey=("#9da3ab", .05, .5), pla_white=("#e6e6e1", 0, .5), pla_drill=("#e8622c", .05, .45),
         tpu_soft=("#e8622c", 0, .7), petg=("#cfe6f0", .1, .15, .22), black=("#17191d", .1, .55), white=("#e8e8e4", 0, .5),
         zinc=("#c3c8cf", .85, .35), steel=("#b4b9c0", .9, .32), steel_x=("#b4b9c0", .9, .32), steel_y=("#b4b9c0", .9, .32), spring=("#c9ced6", .9, .28), brass=("#c9a24a", .85, .35),
         gold=("#d8ae4b", .9, .3), tin=("#c6cace", .8, .35), can=("#b7bcc3", .8, .4), cast=("#8b9098", .7, .5), cell=("#2f6fb5", .3, .4), cap_blue=("#2148b8", .2, .35), ceramic=("#b79f76", 0, .5),
         ic=("#111215", .2, .5), inductor=("#3b3e44", .4, .5), jst=("#e9e6d8", 0, .55), led=("#ffd34d", 0, .4), lens=("#06080c", .4, .1), flex=("#a87b35", .4, .5), putty=("#80848b", .2, .7),
         pcb_black=("#14171c", .1, .4), pcb_blue=("#17468c", .1, .4), pcb_green=("#1c6a45", .1, .4), pcb_red=("#9b1f1f", .1, .4),
         nylon=("#e7e7df", 0, .5), filament=("#e8622c", 0, .5), fuse=("#e2b13c", .2, .4), rope=("#f0b429", 0, .75), wound=("#f0b429", 0, .75),
         wire_red=("#c92a20", 0, .45), wire_black=("#101114", 0, .45), wire_white=("#e6e6e6", 0, .45), wire_yellow=("#e9bd1f", 0, .45), wire_blue=("#2a63c4", 0, .45), wire_green=("#2b9a52", 0, .45),
         wire_orange=("#e8622c", 0, .45), wire_grey=("#8b8f96", 0, .45), wire_purple=("#7a49b0", 0, .45),
         el_alu=("#8d929a", .8, .35), el_cool=("#202228", .6, .4), el_term=("#1f7a3a", 0, .45), el_cap=("#1b3f9e", .2, .35), el_white=("#e8e8e4", 0, .45), el_wrap=("#262a31", .1, .55),
         el_plate=("#353a43", .35, .6), el_red=("#c4140c", 0, .4), el_yellow=("#f0b000", 0, .4), el_case=("#2e3138", .4, .4),
         brio_alu=("#b9bdc4", .85, .3), brio_black=("#141518", .2, .45), brio_soft=("#24262a", 0, .7), brio_glass=("#0b1226", .5, .08), brio_iris=("#1c2c55", .4, .2), brio_led=("#7ef0a0", 0, .4),
         rc_case=("#9096a0", .75, .4), rc_end=("#c0c4ca", .75, .35), rc_glass=("#0e1620", .3, .1), rc_digit=("#ff453a", 0, .4), rc_ink=("#d8dbe0", 0, .5))

table = [(r, "dart", r[0] in PARTS.DART_ELECTRIC) for r in PARTS.DART] + [(r, "launcher", False) for r in PARTS.LAUNCHER] + [(r, "launcher", True) for r in PARTS.ELECTRONICS]


def look(name):
    """materials that look the same share one name (fewer draw calls)"""
    return next(k for k, v in C.items() if v == C[name])


def load(path):
    src = np.load(path); meta = json.loads(str(src["meta"])); owner = {}
    for i, o in enumerate(meta["objects"]):
        hits = []
        for n, (row, grp, el) in enumerate(table):
            for pat in row[4].split():
                if pat == o["name"]: hits.append((2, n))
                elif pat.endswith("*") and o["name"].startswith(pat[:-1]): hits.append((1, n))
        if not hits: sys.exit("no part for " + o["name"])
        owner[i] = max(hits)[1]
    return src, meta, owner


def weld(v, f, tol=0.002):
    k = np.round(v / tol).astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return v[first].astype(np.float32), f[ok]


def ribbed(v, sides=12, pitch=3.1):
    """the close-wound spring (103 turns) as a rod with grooves: the same size and look, a tenth of the triangles"""
    c = v.mean(0); d = np.linalg.svd(v - c, full_matrices=False)[2][0]; t = (v - c) @ d; R = np.percentile(np.linalg.norm(v - c - np.outer(t, d), axis=1), 98)
    e1 = np.cross(d, [0, 1.0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); n = int(round(np.ptp(t) / pitch)); zs = np.linspace(t.min(), t.max(), 2 * n + 1)
    a = np.arange(sides) * 2 * np.pi / sides; ring = np.outer(np.cos(a), e1) + np.outer(np.sin(a), e2)
    V = np.vstack([c + z * d + ring * (R if i % 2 else R - 1.3) for i, z in enumerate(zs)]); F = []
    for i in range(len(zs) - 1):
        for k in range(sides):
            p, q, r, s = i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k; F += [(p, q, r), (p, r, s)]
    return V.astype(np.float32), np.array(F, np.int64)


def thin(name, v, f, lean=1.0):
    """fewer triangles, the shape kept within err millimetres"""
    if name.startswith("base_coil"): return ribbed(v)
    v, f = weld(v, f)
    dart = name.startswith("dart_"); thread = name == "rope" or name.startswith(("dart_wires", "dart_rope", "dart_knot", "dart_ends"))
    err = (0.2 if dart else 0.6) * lean
    cap = 11000 if name == "dart_frame" else 1800 if dart else 1900
    if name == "rope": cap, err = 2600, 0.6
    elif name.startswith("dart_wires"): cap, err = 380, 0.3
    elif name in ("dart_rope", "dart_knot", "dart_ends"): cap, err = 260, 0.25
    elif name.startswith("base_coil"): cap = 2600
    elif name.startswith("base_winch_idler_") and name[-1].isdigit(): cap = 2000
    elif name.endswith("_auger"): cap = 2600
    elif name == "base_watch": cap = 2600
    elif name.startswith(("base_s:", "base_i:", "dart_insert", "dart_screw")): cap, err = 70, 0.4
    cap = int(cap / lean)
    idx = f.astype(np.uint32).reshape(-1)
    for step in range(5):
        if len(idx) // 3 <= 60: break
        dst = np.zeros(len(idx), np.uint32)
        n = mo.simplify(dst, idx, v, target_index_count=max(36, min(cap * 3, len(idx))) if len(idx) > cap * 3 else 36, target_error=err * (1.6 ** step), options=mo.SIMPLIFY_ERROR_ABSOLUTE)
        out = dst[:n]
        if n // 3 <= cap * 1.15: idx = out; break
        idx = out
    if thread and len(idx) // 3 > cap * 1.3:
        dst = np.zeros(len(idx), np.uint32); n = mo.simplify_sloppy(dst, idx, v, target_index_count=cap * 3, target_error=4.0 * mo.simplify_scale(v) ** 0); idx = dst[:n]
    f = idx.reshape(-1, 3).astype(np.int64)
    used, inv = np.unique(f, return_inverse=True)
    return v[used], inv.reshape(-1, 3)


def pieces(src, meta, lean=1.0):
    """every object split by material and thinned -> (index of the object, material, v, f)"""
    for i, o in enumerate(meta["objects"]):
        v, f, mi = src[f"v{i}"].astype(float), src[f"f{i}"].astype(np.int64), src[f"m{i}"]
        for k, mat in enumerate(o["mats"]):
            sel = f[mi == k] if len(o["mats"]) > 1 else f
            if not len(sel): continue
            used, inv = np.unique(sel, return_inverse=True)
            tv, tf = thin(o["name"], v[used], inv.reshape(-1, 3), lean)
            if not len(tf): continue
            if mat not in C: sys.exit("no colour for " + mat)
            yield i, look(mat), tv, tf
