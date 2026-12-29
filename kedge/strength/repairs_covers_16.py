out = []
for v, p, h in (("belly", "cover_belly", 1.1), ("hatch", "hatch", .8)):
    out.append(row(f"{p} 1.6 thicker, PETG, 500 N", f"t16/v_{v}", p, h, None, [("shoe", 1)], "PETG"))
json.dump(out, open("veval5.json", "w"))
