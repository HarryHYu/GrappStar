out = []
for T in (80, 60):
    c = [("ropeX", T/100*.7071), ("ropeY", T/100*.7071)]
    out.append(row(f"frame walls +2 mm, {T} N 45 deg", "v_wall2", "frame", 1.5, None, c, "PPA-CF"))
json.dump(out, open("veval7.json", "w"))
