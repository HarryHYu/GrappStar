"""Reads club.csv (MEASURE_IT.md) and says the pull as a share of the weight.   python club.py club.csv      python club.py --selftest
The first seven columns are those of the sand test, docs/next_version/which_ground/sand_short.csv, so sand_short.py can read the same file. But it divides by 5 kg: for another rover use only the shares from here.
cart locked = your rover, wheels do not turn: kg_first_5cm = HIGHEST kg, kg_60_to_120cm = kg AT THE END (40 cm). The names are old, the sand test has them too.
cart turned = wheels turn: kg_first_5cm = highest kg in the first 4 cm, the second number stays empty.   A round with a stone or something broken does not count at all.   Damp sand is never mixed with dry."""
import csv, re, statistics as st, sys
DEAD = {2: (.9, 1.6, 3.0), 5: (.8, 1.3, 2.3), 10: (.8, 1.2, 2.1)}; TURN = "our guess 0.3 (0 to 0.8), careful 0.6"      # four wheels; the values of which_ground/pull.py, rounded
def num(x, lo=0, hi=20, what="kg on the scale"):
    """None for an empty box. The limits stand in docs/next_version/anchor_tests/limits.json too, a test there holds both together"""
    x = (x or "").strip().replace(",", ".")
    if not x: return None
    if not re.fullmatch(r"\+?(\d*\.?\d+|\d+\.)", x) or not lo <= float(x) <= hi: raise ValueError(f"{what}: {x} cannot be, a number from {lo:g} to {hi:g}")
    return float(x)
def read(fn):
    lines = [l for l in open(fn, encoding="utf-8-sig") if l.strip()]; push = 0.
    for l in lines:
        if l.startswith("#") and "helper_push_kg=" in l: push = num(l.split("helper_push_kg=")[1].split()[0].strip(",;"), 0, 3, "helper_push_kg") or 0.
    body = [l for l in lines if not l.startswith("#") and l.strip(" ,;\n\r")]; sep = ";" if body and body[0].count(";") > body[0].count(",") else ","
    out = []; mass = None; bad = set()
    for i, r in enumerate(csv.DictReader(body, delimiter=sep), 1):
        r = {k: (v or "").strip() for k, v in r.items() if k}; kg = num(r["kg_first_5cm"]); mass = num(r.get("mass_kg"), .2, 50, "mass_kg, the weight of the rover in kg") or mass; piece, end, soil = r["piece"].lower(), r["end"].lower(), r["soil"].lower()
        if end in ("broke", "stone"): bad.add((soil, r["round"])); continue
        if kg is None: continue
        if piece not in ("cart locked", "cart turned"): raise ValueError(f"line {i}: piece must be cart locked or cart turned")
        if not mass: raise ValueError(f"line {i}: mass_kg is missing, the weight of the rover")
        if end not in ("out", "limit"): raise ValueError(f"line {i}: end must be out, limit, broke or stone. Rear wheels lifted: limit")
        e = num(r["kg_60_to_120cm"]); out.append(dict(soil=soil, round=r["round"], piece=piece, end=end, mass=mass, share=(kg+(push if piece == "cart turned" else 0))/mass, last=e/mass if e is not None and piece == "cart locked" else None))
    return [r for r in out if (r["soil"], r["round"]) not in bad]
def guess(piece, mass):
    if piece == "cart turned": return TURN
    k = min(DEAD, key=lambda m: abs(m-mass)); a, b, c = DEAD[k]; return f"our guess for {k} kg on four wheels {b} ({a} to {c}), more with bigger or six wheels"
def say(rows):
    o = []
    for soil in sorted({r["soil"] for r in rows}):
        for p, name in (("cart locked", "wheels do not turn"), ("cart turned", "wheels turn")):
            q = [r for r in rows if r["soil"] == soil and r["piece"] == p]; v = [r["share"] for r in q]; lim = sum(r["end"] == "limit" for r in q); e = [r["last"] for r in q if r["last"] is not None]
            if v: o.append(f"{soil}, {name}: highest, middle one {st.median(v):.2f} of the weight, from {min(v):.2f} to {max(v):.2f}, {len(v)} pulls"+(f", {lim} stopped at the limit, so the truth is higher" if lim else "")+(f". At the end {st.median(e):.2f}" if e else "")+("" if len(v) >= 3 else ". Fewer than three pulls: only a hint")+(f". {guess(p, q[0]['mass'])}" if soil == "dry sand" else ". We have no guess for this ground"))
    return o
def selftest():
    import os, tempfile; H = os.path.dirname(os.path.abspath(__file__)); head = [l for l in open(H+"/club.csv").read().split("\n") if l.startswith("soil")][0]
    def go(t):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f: f.write(t)
        return f.name
    t = "# helper_push_kg=0,5\n"+head+"\n"+"".join(f"dry sand,{i},cart locked,{a},3,Out,,,{'4' if i == 1 else ''}\ndry sand,{i},cart turned,{b},,{e},,,\n" for i, a, b, e in ((1, '"4,0"', 1.5, "out"), (2, 6, .7, "out"), (3, 5, 0, "limit"), (4, 9, "", "stone")))
    f = go(t); o = say(read(f)); assert "middle one 1.25" in o[0] and "3 pulls" in o[0] and "At the end 0.75" in o[0] and "for 5 kg" in o[0] and "middle one 0.30" in o[1] and "limit" in o[1], o          # 4 kg rover; 0.5 kg of push added; round 4 is out
    g = go("# helper_push_kg=0\n"+head.replace(",", ";")+"\n"+"dry sand;1;cart locked;4,5;3,0;out;;;3\n"); assert abs(read(g)[0]["share"]-1.5) < 1e-9
    sys.path.insert(0, H+"/../../next_version/which_ground"); sys.dont_write_bytecode = True; import sand_short; q = sand_short.read(f); assert sorted(x["kg"] for x in q if x["piece"] == "cart turned") == [.5, 1.2, 2.]
    [os.unlink(x) for x in (f, g)]; assert read(H+"/club.csv") == []; print("selftest ok")
if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    elif len(sys.argv) != 2: sys.exit(__doc__)
    else: print("\n".join(say(read(sys.argv[1]))) or "no pulls in the table")
