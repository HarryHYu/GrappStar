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
    print(json.dumps(dict(zip=zf, by_material=by_mat, totals=rep.get("totals")), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
