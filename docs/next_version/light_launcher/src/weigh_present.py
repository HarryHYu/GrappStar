"""The present launcher, part by part, from base/out/d51/BOM.csv.  python weigh_present.py"""
import csv, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../base/out/d51/BOM.csv")
G = {"Fitting the car motor": "motor_plate motor_cover motor_disc motor_pinion motor_puck motor_shaft",
     "Gears that share one motor with the winch": "drum_coupler winch_bracket winch_idler_1 winch_idler_2 winch_idler_3 winch_idler_bar winch_gear winch_sw_index",
     "Gears that draw the sled": "launch_big_gear launch_drive_gear launch_gear_stub launch_sleeve drum_shaft launch_spacer_big launch_spacer_drive launch_key_sprag launch_key_backstop",
     "The winch itself": "winch_frame winch_bushing winch_collar winch_drum winch_shaft winch_finger_collar winch_finger_drum launch_winch_key_l launch_winch_key_r",
     "Rail, side plates": "launch_rail_front launch_rail_rear launch_side_l launch_side_r",
     "Sled, pins, bumpers, contacts": "launch_carriage launch_carriage_yoke launch_pin_gate_l launch_pin_gate_r launch_pin_yoke_l launch_pin_yoke_r launch_bumper_l launch_bumper_r launch_sw_home launch_sw_seated",
     "Deck": "frame_deck_1 frame_deck_2", "Electronics box": "frame_ebay frame_ebay_esp_clamp frame_ebay_lid"}
m = {r["name_or_ref"]: float(r["mass_g_total"]) for r in csv.DictReader(open(F)) if r["section"] == "printed"}
used = [p for v in G.values() for p in v.split()]; assert sorted(used) == sorted(m), set(used) ^ set(m)
for k, v in G.items(): print(f"{k:45s} {sum(m[p] for p in v.split()):6.0f} g")
print(f"{'All printed parts':45s} {sum(m.values()):6.0f} g")
