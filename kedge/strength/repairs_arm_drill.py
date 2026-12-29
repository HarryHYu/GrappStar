out = []
for T in (80, 120):
    f = T / 2 * 1.31
    for nm, c in (("straight", [("side_z", f / 100)]), ("45 deg", [("side_z", f * .7071 / 100), ("side_y", f * .7071 / 100)])):
        out.append(row(f"arm, radius +1.0 and side walls, {T} N {nm}", "v_arm2", "drill_leg_L", .9, None, c, "PPA-CF"))
        out.append(row(f"drill now, {T} N {nm}", "", "drill_leg_L_auger", 1.1, None, c, "PPA-CF", (1, 0, 0)))
        out.append(row(f"drill thicker neck, {T} N {nm}", "v_drill", "drill_leg_L_auger", 1.1, None, c, "PPA-CF", (1, 0, 0)) if os.path.exists(f"{W}/v_drill/res_drill_leg_L_auger_side_y.npz") else None)
        out.append(row(f"drill printed lying, {T} N {nm}", "v_lie", "drill_leg_L_auger", 1.1, None, c, "PPA-CF", (0, 0, 1)))
json.dump([o for o in out if o], open("veval2.json", "w"))
