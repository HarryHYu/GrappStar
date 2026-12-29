out = []
for tag, v in (("frame now", ""), ("frame, keel taper", "v_keel"), ("frame, wider keel", "v_keel2")):
    fe.WORK = f"{W}/{v}" if v else W; m = fe.Model("frame", 1.5); X_, Y_ = fe.get("frame_ropeX", m), fe.get("frame_ropeY", m); skip = np.r_[X_[1], Y_[1]]
    for T in (80, 120):
        p = fe.combine([X_[0], Y_[0]], [T / 100 * .7071] * 2).peak(skip); s = (168 / p["along"], 57 / p["across"])
        print(f"{tag}, {T} N 45 deg: along {p['along']:.0f} across {p['across']:.0f} SF {s[0]:.2f}/{s[1]:.2f} at {p['along_at']} {p['across_at']}")
        out.append(dict(tag=f"{tag}, {T} N 45 deg", along=p["along"], across=p["across"], sf_along=s[0], sf_across=s[1]))
json.dump(out, open("veval4.json", "w"))
