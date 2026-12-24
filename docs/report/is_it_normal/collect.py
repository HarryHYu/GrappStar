"""Puts the three hand-read tables together into pulls_of_others.csv.   Only used once, by the machine that read the papers"""
import csv, sys
LINK = dict(christensen=("Christensen", 1961, "https://www.geo.dk/media/1390/geodgibulletinno12.pdf"), jug=("Jugdernamjil and others", 2021, "https://cot.unhas.ac.id/journals/index.php/ialt_lti/article/download/1074/855"), albert=("Albert and others", 1999, "https://www.barabasi.com/media/pub_imports/files/59.pdf"),
    swick=("Swick", 1984, "https://vtechworks.lib.vt.edu/bitstreams/c97db5f0-82c4-4791-9446-20cc8b586f31/download"), smiley=("Smiley and others", 2003, "https://auf.isa-arbor.com/content/isa/29/5/295.full.pdf"), houette=("Houette and others", 2023, "https://par.nsf.gov/servlets/purl/10493573"),
    rootanchor=("Root type anchor", 2025, "https://arxiv.org/pdf/2511.10901"), robosoft=("Li, Tolley, Gravish", 2025, "https://gravishlab.ucsd.edu/PDF/RoboSoft_2025.pdf"), spike=("Spike anchor, Earth and Space", 2022, "https://arxiv.org/pdf/2205.00840"),
    plough=("Kainth and others", 2025, "https://aschepelmann.github.io/papers/ICRA2025.pdf"), ship=("Bird and others", 2025, "https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n"), idaho=("University of Idaho students, for NASA", 1995, "https://ntrs.nasa.gov/api/citations/19950006277/downloads/19950006277.pdf"))
OUT = dict(zhang="measured by another team, only reported there", kimchong="the sand was pressed down with 100 kPa, and the force scale is not clear")
WHY = dict(smiley="pulled 45 or 55 degrees up, and the side that faced the pull is not said", plough="width in the sand, depth and weight of the sand are not given", ship="pulled at a slant, and the force scale of the figure is not certain")
R = []
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f, encoding="utf-8")):
        s = r["source"]
        if s in OUT: continue
        w, y, k = r["width_mm"], r["weight_kn_m3"], ""
        if s == "albert": y, r["weight_given"] = "14.7", "guessed: glass 2.5, 60 % full"
        if s == "rootanchor": y, r["weight_given"] = ("15.1", "guessed: quartz 2.65, 58 % full") if "regolith" not in r["soil"] else ("", "no")
        if s in WHY: k = WHY[s]
        elif s == "robosoft" and ("vibrating" in r["thing"] and "not" not in r["thing"] and "no vibration" not in r["thing"] or not w): k = "vibrating, or its width when blown up is not given"
        elif s == "idaho" and r["direction"] not in ("up", "level"): k = "pulled at a slant, or the angle is not said"
        elif not (w and y and r["depth_mm"]): k = "weight of the soil, width or depth is not given"
        n = float(r["force_n"]) / (float(y) * 1e3 * (float(r["depth_mm"]) / 1e3) ** 2 * float(w) / 1e3) if not k else None
        held = s == "spike" and "21 mm" not in r["thing"] or s == "spike" and r["soil_class"] == "damp sand"
        R.append(dict(who=LINK[s][0], year=LINK[s][1], link=LINK[s][2], place=r["place"], read=r["read"], thing=r["thing"], group=r["group"], width_mm=w, depth_mm=r["depth_mm"], direction=r["direction"], soil=r["soil"], soil_class=r["soil_class"], weight_kn_m3=y, weight_given=r["weight_given"], force_n=r["force_n"], low_n=r["low_n"], high_n=r["high_n"], pulls=r["pulls"], at_least="yes" if held else "", scaled=f"{n:.3g}" if n else "", not_in_picture=k, note=r["note"].strip()))
with open("pulls_of_others.csv", "w", newline="", encoding="utf-8") as f: q = csv.DictWriter(f, R[0].keys()); q.writeheader(); q.writerows(R)
u = [r for r in R if r["scaled"]]; print(len(R), "pulls,", len({r["who"] for r in R}), "sources; in the picture", len(u), "from", len({r["who"] for r in u}))
