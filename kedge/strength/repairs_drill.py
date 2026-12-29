out = []
def peak2(v, part, h, combos, norm, xmax=56.0):
    fe.WORK = f"{W}/{v}" if v else W; fe.NORMAL[part] = norm
    m = fe.Model(part, h); got = [fe.get(f"{part}_{n}", m) for n, _ in combos]; skip = np.unique(np.concatenate([g[1] for g in got])); best = None
    for sg in (1, -1):
        r = fe.combine([g[0] for g in got], [sg * w for _, w in combos]); r.m.T = m.T[(m.X[m.T[:, :4], 0] < xmax).all(1)]
        p = r.peak(skip); r.m.T = m.T; s = (fe.MAT["PPA-CF"][2] / p["along"], fe.MAT["PPA-CF"][3] / p["across"])
        if best is None or min(s) < min(best[1]): best = (p, s)
    return best
for T in (80, 120):
    f = T / 2 * 1.31
    for nm, c in (("straight", [("side_z", f / 100)]), ("45 deg", [("side_z", f * .7071 / 100), ("side_y", f * .7071 / 100)])):
        for tag, v, n in (("now", "", (1, 0, 0)), ("thicker neck", "v_drill", (1, 0, 0)), ("printed lying", "v_lie", (0, 0, 1))):
            p, s = peak2(v, "drill_leg_L_auger", 1.1, c, n)
            print(f"drill {tag}, {T} N {nm}: along {p['along']:.1f} across {p['across']:.1f} SF {s[0]:.2f}/{s[1]:.2f} at {p['along_at']} {p['across_at']}")
            out.append(dict(tag=f"drill {tag}, {T} N {nm}", along=p["along"], across=p["across"], sf_along=s[0], sf_across=s[1]))
json.dump(out, open("veval3.json", "w"))
