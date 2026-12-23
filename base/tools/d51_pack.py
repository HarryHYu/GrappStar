"""D51 print pack zip: python -m tools.d51_pack OUT  (after tools.pack OUT OUT/pack --stages stages)

Writes OUT/pack/grappstar_d51_print_pack.zip:
    stages/<stage>/   the sheet (PDF) and the 3MF plates of the test stages: this is what is printed
    ASSUMPTIONS.md    the guessed numbers and how to check them
    STL/<material>/   every part of the finished machine alone, in its print position (for a lost or broken part)
    PRINT_SHEET.pdf, print_report.json, README.txt
Then it appends the screws and brass inserts (cad/parts/hardware.py) to OUT/BOM.md. Stops with an error when a plate is
older than the model (tools.pack finds that) or when the base needs more brass inserts than there are.
"""
from __future__ import annotations

import glob
import json
import os
import sys
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]
ZIP = "grappstar_d51_print_pack.zip"
OTHER = [
    ("Pull springs, 165 mm long and 16 mm thick (Century C-243, Bunnings 0487961)", "1 to 3", "between the front rail and the yoke; the machine works with 1, 2 or 3"),
    ("One-way bearing, 20 mm hole, 47 mm outside", "2", "one in the drive gear, one in the big gear"),
    ("Car wiper motor with its white wheel and its steel pin", "1", "behind the motor plate, printed cover instead of the steel one"),
    ("Filament 1.75 mm, plain PLA", "about 1 m", "two 40 mm bits are the fuse of the drive (new ones every 10 shots with three springs); 40 mm bits with two melted heads keep pins, axle and rings on"),
    ("Rope: Dyneema braid, 1 mm thick", "9 m", "on the drum (12 would fit, but a loose loop then climbs over the rim); the other end is tied into the dart"),
    ("Computer board ESP32-S3 DevKitC-1", "1", "electronics box"),
    ("Motor driver BTS7960 (IBT-2, the one with the big heat sink)", "1", "electronics box"),
    ("Fuse holder for a wire with a 20 A fuse", "1", "electronics box"),
    ("Piece of hole board, 55 x 31 mm, with the resistors", "1", "electronics box (firmware/base/WIRING.md)"),
    ("Thin wire", "about 3 m", "six wires for the three contact levers"),
    ("Cable ties", "2", "fuse holder in the box, strap of the Jetson"),
]


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    from tools.params import load_params
    from cad.parts import hardware as HW
    P = load_params()
    out = argv[0]
    pack = os.path.join(out, "pack")
    asm = json.load(open(os.path.join(out, "asm.json")))
    rep = json.load(open(os.path.join(pack, "print_report.json")))
    if not rep.get("stages"):
        raise SystemExit("run tools.pack with --stages stages first")
    faults = list(rep.get("errors") or []) + HW.check(P)
    printed = [p for p in asm["parts"] if p.get("printed")]
    zf = os.path.join(pack, ZIP)
    with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
        for d in sorted(glob.glob(os.path.join(BASE, "stages", "[0-9]_*"))):
            for f in sorted(os.listdir(d)):
                if f.endswith((".3mf", ".pdf", ".py")):
                    z.write(os.path.join(d, f), f"stages/{os.path.basename(d)}/{f}")
        z.write(os.path.join(BASE, "spec", "ASSUMPTIONS.md"), "ASSUMPTIONS.md")
        for p in sorted(printed, key=lambda q: (q["material"], q["name"])):
            f = os.path.join(pack, "stl", p["name"] + ".stl")
            if not os.path.exists(f):
                raise SystemExit(f"missing STL {f}")
            q = int(p.get("qty") or 1)
            z.write(f, f"STL/{p['material']}/{p['name']}" + (f"_x{q}" if q > 1 else "") + ".stl")
        for f in ("PRINT_SHEET.pdf", "print_report.json"):
            z.write(os.path.join(pack, f), f)
        L = ["GrappStar base: print pack", "",
             "stages/0 to stages/5: do these in order. Each folder has a sheet (PDF) and its 3MF plates.",
             "Everything is printed at 0.2 mm, 100 % infill, without supports.",
             "ASSUMPTIONS.md: the numbers that are guesses, and how to check each one.",
             "STL/: every part of the finished machine alone, already in its print position.", ""]
        for mat, t in rep.get("totals", {}).items():
            L.append(f"All stages, {mat}: {t['plates']} plates, {t['mass_g'] / 1000:.2f} kg, {t['time_h']:.0f} h on the printer")
        z.writestr("README.txt", "\n".join(L) + "\n")
    bom = os.path.join(out, "BOM.md")
    mark = "## Screws, inserts and the other things"
    if os.path.exists(bom):
        txt = open(bom).read().split("\n" + mark)[0].split("\n## Bought parts")[0]        # the model's list names drawn pieces (a spring is seven)
        t = HW.totals(P)
        rows = [f"| {r['stage']} | {r['place']} | {r['screws']} | {r['inserts'] or ''} | {r['into']} |" for r in HW.rows(P)]
        rows.append(f"| 1 | small bar with three holes of the fit test |  | {HW.COUPON_INSERTS} | |")
        with open(bom, "w") as fh:
            fh.write(txt + "\n" + mark + "\n\nOnly one kind of screw: M3 x 8. Brass inserts M3 x 4 x 5. "
                     f"{t['screws']} screws and {t['inserts']} inserts in all ({t['inserts_all_new']} if the inserts of the two PLA try parts are not pulled out and used again: cover {HW.TRY_INSERTS[2]}, yoke {HW.TRY_INSERTS[4]}; "
                     f"the base may use {HW.HAVE_INSERTS_BASE} of the {HW.HAVE_INSERTS} inserts). Three more screws if the old ones of the motor's cover are gone.\n\n"
                     "| stage | place | screws | inserts | the screw goes into |\n|---|---|---|---|---|\n" + "\n".join(rows)
                     + "\n\n| other things | count | where |\n|---|---|---|\n" + "\n".join("| " + " | ".join(r) + " |" for r in OTHER) + "\n")
    print(json.dumps(dict(zip=zf, parts=len(printed), totals=rep.get("totals"), faults=faults), indent=1))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
