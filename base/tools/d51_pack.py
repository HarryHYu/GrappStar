"""D51 print pack zip: python -m tools.d51_pack OUT  (after tools.pack OUT OUT/pack)

Writes OUT/pack/grappstar_d51_print_pack.zip: STL/<material>/<part>[_x<qty>].stl (print orientation), the 3MF plates
for the Bambu X2D (plates/), PRINT_SHEET.pdf and print_report.json, and a short README.txt with the counts, the print
time and grams per material (from print_report.json). Prints the totals.
"""
from __future__ import annotations

import json
import os
import sys
import zipfile

ZIP = "grappstar_d51_print_pack.zip"
HARDWARE = [
    ("M3 x 4 x 5 heat-set insert", "40", "deck 20 (motor leg, drive bracket, end block, bay, Jetson tray), motor plate 4, puck rim 8, electronics bay 8"),
    ("M3 x 25 SHCS + washer + nyloc", "15", "deck to the rover plate (drill 3.4 mm)"),
    ("M3 x 6 SHCS", "8", "SW_HOME, SW_SEATED and SW_INDEX contact screws, end cap on the spigot flat, bay lid 4"),
    ("M3 x 8 SHCS", "4", "winch far bushing ring 2, ESP32 clamp 2"),
    ("M3 x 10 SHCS", "36", "motor leg 4, drive bracket 4, end block 4, Jetson tray 4, bay floor pads 4, yoke 2, contact lever roots 2, splice straps 8, perfboard 2, winch finger 2"),
    ("M3 x 12 SHCS", "20", "leg bridge 2, puck rim 8, can stay 2, stop frame rear feet 4, spring bridge legs 4"),
    ("M3 x 16 SHCS", "5", "stop frame front feet 4, lip roller axle 1"),
    ("M3 x 20 SHCS", "20", "rail flange pairs 8, stop spring draw screws 4, SW_INDEX block 2, end block pad 2, winch frame to the rail block 4"),
    ("M3 nut", "11", "rail flanges 8, contacts 3"),
    ("M3 nyloc", "1", "lip roller axle"),
    ("M6 bolt and nut (motor bosses)", "3", "wiper on the puck (size per MEASURE A4 / A8)"),
    ("Cable ties", "6", "can stay, wire strain relief, the Jetson strap 2"),
    ("CA glue", "1", "winch dog ring on the drum hub, drum gear on the shaft, idler pin end"),
]


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    out = argv[0]
    pack = os.path.join(out, "pack")
    asm = json.load(open(os.path.join(out, "asm.json")))
    rep = json.load(open(os.path.join(pack, "print_report.json")))
    printed = [p for p in asm["parts"] if p.get("printed")]
    by_mat = {}
    zf = os.path.join(pack, ZIP)
    with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(printed, key=lambda q: (q["material"], q["name"])):
            f = os.path.join(pack, "stl", p["name"] + ".stl")
            if not os.path.exists(f):
                raise SystemExit(f"missing STL {f}")
            q = int(p.get("qty") or 1)
            z.write(f, f"STL/{p['material']}/{p['name']}" + (f"_x{q}" if q > 1 else "") + ".stl")
            m = by_mat.setdefault(p["material"], dict(parts=0, copies=0))
            m["parts"] += 1
            m["copies"] += q
        for f in sorted(os.listdir(os.path.join(pack, "plates"))):
            if f.endswith(".3mf"):
                z.write(os.path.join(pack, "plates", f), f"plates/{f}")
        for f in ("PRINT_SHEET.pdf", "print_report.json"):
            if os.path.exists(os.path.join(pack, f)):
                z.write(os.path.join(pack, f), f)
        tot = rep.get("totals", {})
        L = ["GrappStar D51 MVP base: print pack", "",
             "STL/PLA and STL/PPA-CF: one file per printed part in print orientation (_xN = print N copies).",
             "plates/: 3MF plates for the Bambu X2D (one material per plate).", ""]
        for mat, m in sorted(by_mat.items()):
            t = tot.get(mat, {})
            L.append(f"{mat}: {m['parts']} parts ({m['copies']} copies), about {t.get('mass_g', 0):.0f} g, "
                     f"{t.get('time_h', 0):.1f} h, {t.get('plates', '?')} plates")
        L += ["", "Settings, supports and the part list: PRINT_SHEET.pdf. Build order: the D51 build sheet (guide.pdf)."]
        z.writestr("README.txt", "\n".join(L) + "\n")
    # D51 hardware from the build steps (the model only carries some screws): appended to OUT/BOM.md once
    bom = os.path.join(out, "BOM.md")
    if os.path.exists(bom) and "## D51 hardware" not in open(bom).read():
        with open(bom, "a") as fh:
            fh.write("\n## D51 hardware (all in hand; counts from the build steps)\n\n| item | count | where |\n|---|---|---|\n")
            for row in HARDWARE:
                fh.write("| " + " | ".join(row) + " |\n")
    print(json.dumps(dict(zip=zf, by_material=by_mat, totals=rep.get("totals")), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
