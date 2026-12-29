out = []
for T in (80, 60):
    c = [("ropeX", T/100*.7071), ("ropeY", T/100*.7071)]
    out.append(row(f"frame walls +1 mm, {T} N 45 deg", "v_wall", "frame", 1.5, None, c, "PPA-CF"))
    out.append(row(f"frame now, {T} N 45 deg", "", "frame", 1.5, None, c, "PPA-CF"))
json.dump(out, open("veval6.json", "w"))
