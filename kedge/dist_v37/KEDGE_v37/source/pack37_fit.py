"""KEDGE v37 PLA fit-test plate: the PPA-CF frame and its bolt-on parts, and the PETG case, all on one plate in PLA (the TPU nose, cell clamps and leg plugs: plate D, in TPU),
to check sizes and fits (motors, cells, boards, covers sliding on, tail plate) before the real materials.
Same orientations as the real pack (pack_v37/*.stl). Not for flying: PLA is weaker and fits may differ slightly from PPA-CF.
  python3 pack37_fit.py PACK [T|U]   (T: frame, case; U: moving parts; the TPU nose, cell clamps and leg plugs stay TPU)"""
import sys, json, trimesh
from cleanmesh import whole, write_3mf
from platenames37 import path
PK = sys.argv[1] if len(sys.argv) > 1 else "pack_v37"
PLATES = {"T": ["frame", "tail_plate", "deck", "deck2", "leg_carrier", "cap_L", "cap_R", "cover_top", "cover_belly", "hatch"],     # 22 Dec: the nose is printed in TPU (plate D): its snap needs the stretch
          # U: the moving parts (drill arms and augers, axle couplers, righting leg and its couplers and plugs)
          "U": ["drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger", "coupler_L", "coupler_R", "righting_leg",
                "leg_coupler_L", "leg_coupler_R"]}                       # (round 3: the leg plugs are TPU, they stay TPU)
PL = sys.argv[2] if len(sys.argv) > 2 else "T"
NAMES = PLATES[PL]
MS = {n: trimesh.load(f"{PK}/{n}.stl", force="mesh") for n in NAMES}
if PL == "U":                                                 # round 5: the leg couplers are the smallest part and meant to give first: two spares
    for k in ("leg_coupler_spare_1", "leg_coupler_spare_2"): MS[k] = MS["leg_coupler_L"]; NAMES = NAMES + [k]
def place(names, bed=250.0, gap=8.0):
    out, x, y, row = {}, 0.0, 0.0, 0.0
    for n in sorted(names, key=lambda n: -MS[n].extents[1]):
        e = MS[n].extents
        if x + e[0] > bed: x, y, row = 0.0, y + row + gap, 0.0
        m = MS[n].copy(); m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]]); out[n] = m
        x += e[0] + gap; row = max(row, e[1])
    assert y + row <= bed + 1, ("plate overflow", y + row)
    return out
pl = place(NAMES, bed=236.0, gap={"T": 18.0, "U": 12.0}[PL])           # 22 Dec: room for the 8 / 5 mm brims
write_3mf({n: whole(m) for n, m in pl.items()}, path(PK, f"{PL}_PLA_fit_test"))
ext = trimesh.util.concatenate(list(pl.values())).bounds
vol = sum(m.volume for m in pl.values()) / 1000
fp_ = ext[1] - ext[0]
assert fp_[0] <= 236 and fp_[1] <= 236, ("PLA fit plate %s does not fit a 256 bed with 10 mm margin" % PL, fp_)    # round 4 review: Harry's 256 bed
json.dump(dict(plate=PL, parts=sorted(pl), footprint_mm=[round(float(v), 1) for v in fp_], grams_PLA=round(vol * 1.24, 1)), open(f"{PK}/plate_{PL}_PLA_fit_test.json", "w"), indent=1)
print("parts", len(pl), "plate footprint %.0f x %.0f, height %.0f mm" % tuple(ext[1] - ext[0]), "solid volume %.1f cm3 = %.0f g PLA if solid" % (vol, vol * 1.24))
for n, m in pl.items(): print(f"  {n:12s} {m.extents.round(1)}")
