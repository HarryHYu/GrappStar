"""The launcher's longest plates cut into smaller prints. Every part stays at the very place it has on its plate, so nothing new can touch and the pictures in the books stay true.
python split.py      writes plates/, opens and slices every file with the real Bambu Studio by the project's strict check (R.check), writes split.json"""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, ".."), os.path.join(H, "../attack")]
from attack import R, ROOT; from dataclasses import replace
S = "base/print_sets/"; OUT = "docs/next_version/faster_print/doctor/plates"; B, M = "1_launcher_by_hand_PLA_", "3_launcher_motor_side_PLA_"
CUT = {                                                    # plate: {letter_name: parts, in the order to print them}
    B + "1_of_7_with_brim": {"a_winch_turning_parts": ["winch_shaft", "winch_drum", "winch_collar", "winch_bushing", "bearing_key_1", "bearing_key_2"], "b_winch_frame_and_crank": ["winch_frame", "hand_crank", "launch_drive_gear"]},
    B + "5_of_7_with_brim": {"a_front_rail": ["launch_rail_front"], "b_wide_fork": ["launch_carriage_yoke"], "c_small_deck_tile": ["frame_deck_2"]},
    B + "6_of_7_with_brim": {"a_sled_and_axles": ["launch_carriage", "launch_sleeve", "launch_gear_stub", "crank_extension"], "b_big_gear": ["launch_big_gear"]},
    B + "7_of_7_with_brim": {"a_rear_rail_and_red_bar": ["launch_rail_rear", "safety_bar"], "b_dummy_dart": ["dummy_dart"]},
    M + "4_of_4_with_brim": {"a_gears_and_main_shaft": ["drum_shaft", "winch_gear", "winch_idler_1", "winch_idler_3", "frame_ebay_esp_clamp"], "b_electronics_box": ["frame_ebay"]},
    "5_launcher_strong_parts_PPACF_with_brim": {"a_sled_and_small_parts": ["launch_carriage", "launch_gear_stub", "spring_pin_1", "spring_pin_2", "spring_pin_3", "spring_pin_4", "bearing_key_1", "bearing_key_2"],
                                                "b_tall_parts": ["launch_carriage_yoke", "launch_sleeve", "winch_shaft", "winch_collar"], "c_motor_side": ["drum_shaft", "motor_shaft", "motor_pinion", "winch_gear"]}}
def short(p): return p.replace("_with_brim", "").replace("_of_7", "").replace("_of_4", "").replace("PPACF", "PPACF_")
def do(q):
    plate, let, names = q; job = next(j for j in R.TABLE if os.path.basename(j.file) == plate + ".3mf"); P = [p for p in R.shapes(job) if p[0] in names]; assert len(P) == len(names), (plate, let)
    f = f"{OUT}/{short(plate)}{let}.3mf"; j = replace(job, file=f, out=OUT, centre=False); fn = os.path.join(ROOT, f)
    if os.path.exists(fn): os.remove(fn)
    R.write(fn, P, j, R.picture(P, R.COLOUR[job.plastic])); r = R.check(j); return os.path.basename(f), dict(plate=plate, parts=names, min=round(r["time_h"] * 60), g=r["grams"], bad=r["bad"], warnings=r["warnings"], notes=r["notes"])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    Q = [(p, l, n) for p, c in CUT.items() for l, n in c.items()]; O = {p: sorted(n for n, *_ in R.read(f"{ROOT}/{S}ready/{p}.3mf")) for p in CUT}
    for p, c in CUT.items(): assert sorted(sum(c.values(), [])) == O[p], (p, set(O[p]) ^ set(sum(c.values(), [])))
    os.makedirs(f"{ROOT}/{OUT}", exist_ok=True); D = {}
    with ProcessPoolExecutor(3) as ex:
        for f, r in ex.map(do, Q): D[f] = r; print(f"{r['min']:5d} min {r['g']:6.1f} g {'NOT OK' if r['bad'] else 'ok'} {f} {r['bad'] or ''} {r['notes'] or ''}", flush=True)
    json.dump(D, open(H + "/split.json", "w"), indent=1); W = json.load(open(H + "/doctor.json"))
    for p in CUT: t = [r for r in D.values() if r["plate"] == p]; print(f"{p}: {W[p + '.3mf']['min']} min -> {sum(r['min'] for r in t)} min in {len(t)}, longest {max(r['min'] for r in t)}")
