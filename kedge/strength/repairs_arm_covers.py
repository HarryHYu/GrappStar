out = []
for T in (80, 120):
    f = T / 2 * 1.31
    for nm, c in (("straight", [("side_z", f / 100)]), ("45 deg", [("side_z", f * .7071 / 100), ("side_y", f * .7071 / 100)])):
        out.append(row(f"arm now, {T} N {nm}", "", "drill_leg_L", .9, None, c, "PPA-CF"))
        out.append(row(f"arm with side walls, {T} N {nm}", "v_arm", "drill_leg_L", .9, None, c, "PPA-CF"))
for v, p, h in (("top", "cover_top", 1.1), ("belly", "cover_belly", 1.1), ("hatch", "hatch", .8)):
    out.append(row(f"{p} 0.8 thicker, PETG, 500 N", f"v_{v}", p, h, None, [("shoe", 1)], "PETG"))
    out.append(row(f"{p} same shape in PPA-CF, 500 N", f"v_petg_{v}", p, h, None, [("shoe", 1)], "PPA-CF"))
json.dump(out, open("veval1.json", "w"))
