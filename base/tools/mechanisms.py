"""The base station taken apart by mechanism (not by CAD owner): which parts belong to each mechanism, what each one
does, what drives it, and when it works in the mission. Used by tools.sim (the "show" picker in the sim page) and by
scripts/make_site.py (the "Mechanisms one by one" page).

    python -m tools.mechanisms OUT [--shots]     prints the groups and counts; --shots writes OUT/shots/mech_<key>.png

A part may sit in more than one group (the switches also appear under "Switches and sensors"). Every part that no
mechanism names falls into "Frame and electronics", so the groups always cover the whole assembly.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from fnmatch import fnmatchcase

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# key, title, part name patterns, the TIMELINE phase to picture it in, and the plain-language description
MECHS = [
    dict(key="power", title="Motor and torque limiter", phase="cock",
         parts=["frame_wiper_motor", "frame_wiper_shaft", "frame_motor_adapter", "frame_motor_leg", "frame_can_stay",
                "drum_coupler_hub", "drum_coupler", "drum_shear_pin", "drum_shaft", "drum_index_block",
                "drum_index_lever", "drum_magnet_cap", "sensors_as5600*"],
         job="The one actuator. A 12 V car wiper motor (about 45 rpm, self-locking worm gearbox) turns the main shaft "
             "for everything: launch, aim, wrap drive, reel and take-up.",
         drive="12 V from the BTS7960 driver; direction and duty from the ESP32.",
         when="Every phase that moves something.",
         how="The coupler hub clamps on the wiper shaft (D bore on the flats, M8 nut). A printed shear pin passes the "
             "torque to the coupler and breaks at about 5 N m, so a jam breaks a 10 cent pin, not a gear. The coupler "
             "carries the 50T bus gear (always turning with the motor, it feeds the take-up) and drives the hex main "
             "shaft. The AS5600 magnet sensor on the shaft end reads the wiper angle; a 6-bump cam and contact is the "
             "fallback when there is no magnet.",
         note="Everything downstream shares this one motor, which is why the rest exists: each other mechanism is a way "
              "of choosing what this motor turns."),
    dict(key="selector", title="Selector drum (the gear shifter)", phase="reel_engage",
         parts=["drum_drum_a", "drum_drum_b", "drum_axle", "drum_n20", "drum_n20_*", "drum_fork", "drum_rail",
                "drum_collar", "drum_dogring_launch", "drum_dog_post", "drum_gear_reel", "drum_reel_washer",
                "drum_bracket_a", "drum_bracket_b", "drum_switch_block", "drum_sw_lever_*", "drum_hand_lever"],
         job="Chooses what the wiper drives: the launcher (LAUNCH), nothing (NEUTRAL), the wrap cup (WRAP) or the "
             "capstan (REEL), always in that physical order.",
         drive="A small N20 gearmotor (12:1 onto the drum, about 8 deg/s), from the DRV8833.",
         when="Between phases: LAUNCH for aim and cock, NEUTRAL after the shot, WRAP right after landing, REEL for the "
              "tow and reel-in, then back.",
         how="Drum A and drum B are one barrel on an axle. A groove in drum B moves a springy fork, which slides the dog "
             "collar along the hex main shaft: forward into the LAUNCH dog ring (to the launch sleeve), back into the "
             "REEL gear (to the capstan), or parked between them (NEUTRAL). Drum A also carries the segment gear that "
             "drives the wrap cup while the drum passes its WRAP sector, and a cam that pushes the storage reel brake "
             "bar (clutch LIGHT or FIRM). Three contacts read a Gray code off drum B, so the firmware always knows the "
             "drum position, even after a power cut. A hand lever turns it if the N20 fails.",
         note="This is the densest part of the design: one small motor does the work of a shifter, a wrap motor and a "
              "brake actuator, so its timing (dog windows, code edges, cam positions) has to be right."),
    dict(key="wrap", title="Wrap cup", phase="wrap",
         parts=["drum_idler", "drum_idler_gear", "drum_bracket_idler", "drum_bracket_idler2", "reel_k", "reel_cup",
                "reel_cup_clip", "reel_gk", "reel_k_clip", "reel_gk1", "reel_k_clip2", "reel_ik1*", "reel_ik2*", "reel_k2",
                "reel_gk2", "reel_bk2", "reel_bkx", "reel_lane_k", "reel_tab_k", "reel_ga2", "reel_ikr*", "reel_gkc",
                "reel_kc", "reel_kc_clip", "reel_sw_bracket", "reel_sw_base", "reel_sw_lever", "reel_sw_hw"],
         job="Lays 7 turns of the tether round the capstan right after landing, so the capstan can grip it for the tow.",
         drive="The selector drum's segment gear (N20 power), not the wiper.",
         when="WRAP (right after landing, line still slack) and UNWRAP (before the final approach).",
         how="While the drum turns through its WRAP sector, its segment gear spins the wrap idler (10T pinion, 42T "
             "output). That drives the 24T cup gear under the main axis; a 1:1 riser (30T, idlers 34T and 30T) lifts the "
             "drive to K2, one bevel pair turns it into lane K along the deck, and the rear train (20T, 76T idler, 20T) "
             "turns the cup shaft inside the capstan tube in the reel unit behind the launcher. The cup orbits the "
             "capstan 7 times, its axial ring laying the line on as wraps. A lock arc holds the idler still "
             "outside the sector. SW_ARM rides a track on the cup gear and opens at the cup's home notch, so the "
             "firmware counts the turns.",
         note="This is the step that replaces a person wrapping the line by hand. Without it the capstan cannot pull."),
    dict(key="capstan", title="Capstan winch (tow and reel-in)", phase="tow",
         parts=["reel_wall", "reel_ic*", "reel_cs", "reel_gc", "reel_cs_clip", "reel_bc", "reel_bcx", "reel_lane_c",
                "reel_tab_c", "reel_ga", "reel_icr*", "reel_gc2", "reel_c_clip", "reel_p1*", "reel_p2*", "reel_spacer_*",
                "reel_sprag", "reel_c", "reel_drum"],
         job="Pulls the rover toward the anchored dart (the tow), then reels the released dart back in.",
         drive="The wiper, through the REEL dog of the selector (collar in REEL).",
         when="REEL: fly-in, check pull, tow, reel-in.",
         how="The REEL gear (50T) on the main shaft drives a 41T idler and the 22T C gear (2.27 x wiper speed). One "
             "bevel pair turns the drive into lane C, a 12 mm shaft along the deck to the reel unit behind the launcher, "
             "where 20T, a 58T idler and 20T turn the capstan tube with the capstan drum (40 mm, the builder's v7) 1:1. The "
             "line holds by friction from the 7 wraps (capstan effect). Sprag #2 (CSK20PP) in P1 lets the capstan turn "
             "only in the wind-in sense; the wiper's self-locking worm holds it too. Tension is measured from the motor "
             "current (about 14 N per amp above free running at the dart), with a 55 N cap.",
         note="D50: the capstan sits on the deck in the rail plane, so the unwrapped line runs straight to the rail."),
    dict(key="storage", title="Storage reel, clutch and take-up", phase="flight",
         parts=["reel_sleeve*", "reel_bus", "reel_swing_arm", "reel_gi", "reel_gr", "reel_s", "reel_s_clip", "reel_hub*",
                "reel_brg_*", "reel_t", "reel_rocker", "reel_rocker_pin", "reel_trim_screws",
                "reel_crank", "reel_crank_washer", "reel_crank_screw", "reel_firm_screw", "reel_bar", "reel_bar_cap_*",
                "reel_bar_screws", "reel_t2", "reel_gt2", "reel_bt2", "reel_btx", "reel_bt3x", "reel_lane_t", "reel_post_t",
                "reel_t3", "reel_bt3", "reel_gt3", "reel_ti*", "reel_gs", "reel_ss", "reel_spool", "reel_cheek_*",
                "reel_t_bracket"],
         job="Holds the 20 m of Dyneema: pays it out in flight against a light drag, and winds the slack back in.",
         drive="Payout: the dart pulls it. Take-up: the wiper's forward turns through the bus gear. Drag level: the "
               "selector drum's cam.",
         when="FLIGHT (payout, LIGHT drag), COCK and TIDY (take-up), final approach (FIRM take-up pulls the dart home).",
         how="The free storage spool (d40 core, d62 flanges) turns on two 608s in the reel unit behind the launcher and "
             "follows the clutch hub under the main axis 1:1 (28T, T2, lane T, bevels, 16T, 34T idler, 16T). The hub's "
             "front face is a friction clutch: the rocker, a flexible PPA-CF lever, presses a thrust ring on it. LIGHT "
             "is a fixed 0.25 N at the line (the anti-overrun drag in flight); when the "
             "drum cam pushes the brake bar, the bell crank presses the rocker harder for FIRM (about 5 N, enough to "
             "pull the dart home). The bus gear on the coupler always turns with the wiper. On forward turns only, the "
             "swing arm drags the swing idler into mesh with the reel gear, so the clutch disk winds the reel through "
             "the clutch (it slips once the line is tight). On backward turns the idler swings out.",
         note="The swing idler is a direction-sensitive clutch made of a gear on an arm: forward winds, backward does "
              "nothing."),
    dict(key="launcher", title="Launcher: rail, carriage and springs", phase="cock",
         parts=["launch_rail_*", "launch_carriage", "launch_carriage_yoke", "launch_yoke_peg_*", "launch_anchor_pin_*",
                "launch_spring_*", "launch_stop_*", "launch_guard_*", "launch_dart"],
         job="Throws the dart: two extension springs (9.9 J stored) pull the carriage 241 mm along the rail.",
         drive="Stored spring energy, loaded by the cock train.",
         when="COCK (springs stretched), FIRE (released), then stopped by the flexure stops.",
         how="The rail is printed in three pieces with splice straps. The carriage runs on shoes in the rail, holding "
             "the dart in a cradle with its tail on the pusher. Its yoke holds the two spring pegs (8 mm steel rod). "
             "At the end of the stroke the yoke hits two printed flexure stops (16-loop springs), which take the "
             "carriage's energy so the dart flies on. The dart leaves at about 6.85 m/s for about 4.2 m at 34 deg.",
         note="No trigger mechanism: the release comes from the big gear running out of teeth (next mechanism)."),
    dict(key="cock", title="Cock and release train", phase="cock",
         parts=["launch_sleeve", "launch_drive_gear", "launch_drive_washer", "launch_sprag", "launch_big_gear",
                "launch_gear_washer", "launch_gear_pin", "launch_gear_clip"],
         job="Draws the carriage back against the springs and lets it go at the end, with no separate trigger.",
         drive="The wiper turning FORWARD, through the LAUNCH dog of the selector.",
         when="COCK and FIRE; the reset run after the shot.",
         how="The launch sleeve turns with the main shaft when the collar is in LAUNCH. Sprag #1 inside the 26T drive "
             "gear drives only on forward turns. The drive gear turns the 40T big gear, whose sector layer (27 of 40 "
             "teeth) meshes the rack under the carriage and pulls it back. Past the last tooth the rack is free: the "
             "springs fire. The big gear keeps turning to its toothless gap, ready for the next cock (SW_GAP sees the "
             "gap). On backward turns the sprag freewheels, so aiming does not cock.",
         note="Fire is a geometry event, not an actuator: it happens at a fixed wiper angle, which the firmware tracks."),
    dict(key="aim", title="Aim: splitter, worm and crank-rocker", phase="aim",
         parts=["launch_aim_*"],
         job="Tilts the rail between 6 and 47 deg and holds it there with no power.",
         drive="The wiper turning BACKWARD, through the LAUNCH dog of the selector.",
         when="AIM, and RAIL LOW after the shot (down to 6 deg before the tow).",
         how="The splitter sun is keyed on the launch sleeve. A swing arm on the sleeve carries an idler; a drag pad "
             "in its hub makes it follow the sun's direction, so on backward turns the idler swings into mesh with the "
             "output gear, and on forward turns (cocking) it swings out. The output gear drives a 2:1 bevel pair into a "
             "single-start worm (self-locking), which turns the worm wheel. That wheel is also the crank: crank, conrod "
             "and lug form a crank-rocker that lifts the rail. The worm holds the angle; SW_RAIL_LOW marks the low end.",
         note="This is how one motor direction aims and the other cocks: the sprag and the swing idler split the two "
              "directions."),
    dict(key="tether", title="Tether path", phase="tow",
         parts=["reel_spool", "reel_cup", "reel_drum", "launch_pulley_*", "launch_muzzle_*", "launch_line_*"],
         job="Guides the line from the storage reel past the capstan, up the rail to the dart, without rubbing.",
         drive="Passive.",
         when="Always: payout, wrap, tow, reel-in.",
         how="D50: all in the rail plane, no sideways turn. From the top of the spool pack the line runs under the "
             "capstan, straight through the cup's axial eyelet and on to the one 693ZZ pulley at the rail's rear end "
             "(the line runs under it), then forward along the rail to the pusher, and over the lip roller at the "
             "carriage front when the dart is ahead and below. At the 6 deg tow pitch the whole run is straight; as the "
             "rail aims up its rear end drops and the line wraps round that pulley (about 114 deg at 34 deg).",
         note="The whole-assembly tether check confirms the line clears every part in every phase."),
    dict(key="sensors", title="Switches and sensors", phase="cock",
         parts=["sensors_*", "launch_sw_*", "launch_seat_*", "drum_switch_block", "drum_sw_lever_*", "drum_dog_post",
                "drum_index_block", "drum_index_lever", "drum_magnet_cap", "reel_sw_*"],
         job="Tell the firmware where everything is, so it never has to guess.",
         drive="Passive contacts (printed levers on screw tips) and one AS5600 magnet sensor.",
         when="Always.",
         how="AS5600: wiper angle. Drum code (3 contacts): selector position. Dog contacts: collar fully in. SW_HOME: "
             "carriage at rest. SW_SEATED: dart on the cradle. SW_GAP: big gear in its gap (ready to cock). SW_RAIL_LOW: "
             "rail at the bottom. SW_ARM: wrap cup at home (counts wraps). SW_INDEX: fallback angle source.",
         note="Most of these are printed contacts, not bought microswitches: two screw tips and a printed lever."),
]

FRAME = dict(key="frame", title="Frame and electronics", phase="load", parts=["frame_*"],
             job="Holds everything on the rover and carries the electronics.",
             drive="Passive.", when="Always.",
             how="Four deck tiles bolt to the rover. The motor plate, cheek and legs hold the main axis; the electronics "
                 "bay holds the ESP32, the BTS7960 and DRV8833 drivers, the buck converter and the HX711 option. Guards "
                 "cover the gears and springs; mounts hold the camera and the video receiver.",
             note="")


# D51 (params BUILD == "D51"): one wiper motor, its direction picks the job. Parts as of D53 to D55.
MECHS_D51 = [
    dict(key="power", title="Motor, white wheel and the drive", phase="cock",
         parts=["motor_*", "drum_coupler", "drum_shaft"],
         job="The one motor: a 12 V car wiper motor with a worm that holds by itself. FORWARD draws and shoots, BACKWARD winds the line.",
         drive="Motor driver BTS7960: pin 4 = FORWARD, pin 5 = BACKWARD.", when="Every phase that moves something.",
         how="Only the white wheel in the open gearbox turns, so the drive starts there: a printed cover sits where the steel cover was, "
             "a disc is screwed onto the wheel, a loose ring with two pairs of claws lets the wheel sit a little off centre, and "
             "a 20 mm printed shaft comes out. A small gear (16 teeth) on it turns the main gear (44 teeth) on the main shaft.",
         note="Two bits of 1.75 mm filament hold the small gear on its shaft. If anything jams they break first, at about twice what the draw needs."),
    dict(key="launch", title="Launcher: draw and shoot (FORWARD)", phase="cock",
         parts=["launch_sleeve", "launch_sprag", "launch_drive_gear", "launch_spacer_*", "launch_big_gear", "launch_backstop", "launch_key_*", "launch_gear_stub",
                "launch_carriage*", "launch_pin_*", "launch_spring_*", "launch_bumper_*"],
         job="The big gear draws the sled back by 241 mm against one, two or three springs. Where its teeth end, the sled is free and throws the dart.",
         drive="Main shaft FORWARD, through the one-way bearing in the drive gear.",
         when="Draw (stops at 411 deg of the main shaft), shot (the last tooth lets go between 425 and 433 deg).",
         how="The one-way bearing in the drive gear grips on forward turns and slips on backward ones. A second one in the big gear, on a "
             "fixed axle, lets that gear turn forward only: the drawn sled cannot pull it back. Two soft bumpers catch the yoke at the front.",
         note="There is no way back from a drawn launcher: it is emptied by a shot. A red bar through both walls of the rail blocks the sled while hands are near."),
    dict(key="reel", title="Winch with the collar on a screw", phase="tow",
         parts=["winch_*"],
         job="Winds the line on BACKWARD turns and lets it run freely on FORWARD ones, so the drum spins up with the dart.",
         drive="Second ring of teeth on the main gear (30), three equal gears in a row (26 each), 20 teeth on the winch shaft: 1.5 turns of the drum for one of the main shaft.",
         when="Slack after every step of the draw, tow, reel in, the last bit into the launcher.",
         how="A collar sits on a coarse screw on the winch shaft; a soft finger brakes it, so the turning screw moves it: BACKWARD into the "
             "drum's six teeth (the pull of the line only drives it deeper), FORWARD out again. A second soft finger brakes "
             "the free drum lightly, so no loose loops form.",
         note="No pulley on the line: top of the drum, hole in the yoke and tail of the dart are on one straight line."),
    dict(key="rail", title="Rail and side plates", phase="flight",
         parts=["launch_rail_*", "launch_side_*", "launch_winch_key_*", "launch_line_*", "launch_dart"],
         job="Carries the sled and the dart at a fixed 34 deg.",
         drive="None (fixed).", when="Always.",
         how="The rail is two prints between two flat side plates: square lugs in square holes take the load, six screws only hold them "
             "together. The feet of the side plates hook under two bridges on the deck, one screw at the front of each.",
         note="Distance on flat ground, with the line on, launcher on the ground: about 1.6 m with one spring, 3.4 m with two, 4.7 m with three."),
    dict(key="sensors", title="Contact levers", phase="approach",
         parts=["launch_sw_*", "winch_sw_*"],
         job="Three printed levers with two screws as contact: sled at the front, dart lying in the launcher, and six clicks per turn of the main gear.",
         drive="The moving part presses them.", when="Every move.",
         how="Pins 21 (sled), 41 (dart), 40 (clicks), each against GND. Together with the motor current they tell the program where everything is.", note=""),
]


def groups(names) -> list:
    """[{key, title, phase, parts, job, drive, when, how, note}] for the given part names; the frame group takes every
    part that no mechanism names (so nothing is left out)."""
    names = list(names)
    out, claimed = [], set()
    mechs = MECHS
    try:
        from tools.params import load_params
        if getattr(load_params(), "BUILD", "") == "D51":
            mechs = MECHS_D51
    except Exception:                                   # noqa: BLE001
        pass
    for m in mechs:
        ps = [n for n in names if any(fnmatchcase(n, pat) for pat in m["parts"])]
        claimed.update(ps)
        out.append({**m, "parts": ps})
    fr = FRAME
    if mechs is MECHS_D51:
        fr = dict(FRAME, how="Two deck tiles hook together and are screwed to the rover. On them: the launcher's feet, the motor plate, the gear stand, "
                             "the electronics box (computer board ESP32-S3, motor driver, 20 A fuse) and the rim for the Jetson.")
    out.append({**fr, "parts": [n for n in names if n not in claimed]})
    return out


def stats(asm_json: dict) -> dict:
    """{key: dict(parts, printed, bought, moving, mass_g)} from an exported asm.json."""
    parts = {p["name"]: p for p in asm_json["parts"]}
    joints = {j["name"]: j for j in asm_json["joints"]}

    def moving(jn):
        while jn:
            j = joints.get(jn)
            if j is None:
                return False
            if j["kind"] != "fixed" or j.get("gear"):
                return True
            jn = j["parent"]
        return False

    res = {}
    for g in groups(parts):
        ps = [parts[n] for n in g["parts"]]
        res[g["key"]] = dict(parts=sum(int(p.get("qty") or 1) for p in ps),
                             printed=sum(int(p.get("qty") or 1) for p in ps if p["material"] != "bought"),
                             bought=sum(int(p.get("qty") or 1) for p in ps if p["material"] == "bought"),
                             moving=sum(1 for p in ps if moving(p.get("joint"))))
    return res


def shots(out: str) -> list:
    """OUT/shots/mech_<key>.png: each mechanism alone in the sim, in the middle of its picture phase."""
    from tools.render import run_shots
    from tools.params import load_params
    from tools import timeline as TL
    ph = {p["name"]: p for p in TL.phases(load_params())}
    sd = os.path.join(out, "shots")
    os.makedirs(sd, exist_ok=True)
    url = "file://" + os.path.abspath(os.path.join(out, "sim.html"))
    job, files = [], []
    for m in groups([p["name"] for p in json.load(open(os.path.join(out, "asm.json")))["parts"]]):
        p = ph.get(m["phase"]) or {}
        t = 0.5 * (p.get("t0", 0.0) + p.get("t1", 0.0))
        f = os.path.join(sd, f"mech_{m['key']}.png")
        job.append(dict(file=f, ops=[["SIM_CLEAN"], ["SIM_PAUSE"], ["SIM_SEEK", t], ["SIM_MECH", m["key"]]]))
        files.append(f)
    run_shots(dict(url=url, width=1200, height=820, ready="window.READY === true", shots=job))
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--shots", action="store_true")
    a = ap.parse_args(argv)
    asm = json.load(open(os.path.join(a.out, "asm.json")))
    st = stats(asm)
    for g in groups([p["name"] for p in asm["parts"]]):
        s = st[g["key"]]
        print(f"{g['key']:9s} {s['parts']:3d} parts ({s['printed']} printed, {s['bought']} bought), {s['moving']} moving: {g['title']}")
    if a.shots:
        for f in shots(a.out):
            print(f)


if __name__ == "__main__":
    main()
