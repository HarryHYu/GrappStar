"""What every part looks like in the film scene (material, colour), to which named piece it belongs, how fine its mesh stays."""

import gzip
import json


def load(p):
    """a JSON file, packed or not"""
    return json.load(gzip.open(p, "rt") if p.endswith(".gz") else open(p))


MAT = dict(cf=0, pla=1, tpu=2, steel=3, brass=4, cast=5, pcb=6, wrap=7, plastic=8, petg=9, wire=10, paint=11, chip=12, glass=13, pack=14)

# The colours of the rendered pictures (docs/media/src: orange #ff6a13, blue #1546d2, grey #a3a7ab). Orange and blue are moved a little
# here, because this renderer pulls them towards red and violet: measured on the screen they come out alike.
BLACK, BLUE, GREY, ORANGE, WHITE = "#1b1c1f", "#1161cf", "#a3a7ab", "#f56b13", "#e4e4e0"
LEVER, STEEL, BRASS, CASTC, LINE, FILAMENT = WHITE, "#cdcdce", "#ebc886", "#c4c6c8", "#f5b400", "#e23b2e"


def _p(g, m, c, **k):
    return dict(g=g, m=m, c=c, **k)


def tol_of(L, d):
    return L.get("tol", d)


BASE = {
    "frame_deck_1": _p("deck", "pla", GREY, cap=3000), "frame_deck_2": _p("deck", "pla", GREY, cap=1500),
    "launch_side_l": _p("side_l", "pla", BLUE, cap=5000), "launch_side_r": _p("side_r", "pla", BLUE, cap=4500),
    "launch_rail_rear": _p("rail", "pla", GREY, cap=3200), "launch_rail_front": _p("rail", "pla", GREY, cap=4600),
    "launch_carriage": _p("sled", "cf", BLACK, cap=6500), "launch_carriage_yoke": _p("yoke", "cf", BLACK, cap=7500),
    "launch_big_gear": _p("big_gear", "cf", BLACK, cap=9500, tol=0.02), "launch_backstop": _p("big_gear", "steel", STEEL),
    "launch_drive_gear": _p("drive_gear", "cf", BLACK, cap=5000), "launch_sprag": _p("drive_gear", "steel", STEEL),
    "launch_sleeve": _p("sleeve", "cf", BLACK, cap=2600), "launch_gear_stub": _p("axle", "cf", BLACK, cap=1500),
    "launch_spacer_drive": _p("sleeve", "pla", GREY, cap=900), "launch_spacer_big": _p("axle", "pla", GREY, cap=700),
    "launch_winch_key_l": _p("winch_frame", "pla", GREY), "launch_winch_key_r": _p("winch_frame", "pla", GREY),
    "launch_bumper_l": _p("bumpers", "tpu", ORANGE, cap=3200), "launch_bumper_r": _p("bumpers", "tpu", ORANGE, cap=3200),
    "launch_pin_yoke_l": _p("pins", "cf", BLACK), "launch_pin_yoke_r": _p("pins", "cf", BLACK),
    "launch_pin_gate_l": _p("pins", "cf", BLACK), "launch_pin_gate_r": _p("pins", "cf", BLACK),
    "launch_sw_seated": _p("levers", "pla", LEVER), "launch_sw_home": _p("levers", "pla", LEVER), "winch_sw_index": _p("levers", "pla", LEVER),
    "winch_shaft": _p("winch_shaft", "cf", BLACK, cap=6500, tol=0.02), "winch_gear": _p("winch_gear", "cf", BLACK, cap=5000),
    "winch_collar": _p("collar", "cf", BLACK, cap=7000, tol=0.02), "winch_drum": _p("drum", "cf", BLACK, cap=4500, tol=0.02),
    "winch_idler_1": _p("idlers", "pla", BLUE, cap=5200), "winch_idler_2": _p("idlers", "pla", BLUE, cap=5200),
    "winch_idler_3": _p("idlers", "pla", BLUE, cap=5200), "winch_idler_bar": _p("idler_bar", "pla", BLUE, cap=1500),
    "winch_bushing": _p("winch_frame", "cf", BLACK, cap=1200), "winch_frame": _p("winch_frame", "pla", GREY, cap=3300),
    "winch_finger_collar": _p("fingers", "tpu", ORANGE, cap=900), "winch_finger_drum": _p("fingers", "tpu", ORANGE, cap=900),
    "winch_bracket": _p("stand", "pla", GREY, cap=5500),
    "motor_cover": _p("motor_mount", "cf", BLACK, cap=4500), "motor_disc": _p("motor_inside", "cf", BLACK, cap=1600), "motor_puck": _p("motor_inside", "cf", BLACK, cap=1400),
    "motor_shaft": _p("motor_inside", "cf", BLACK, cap=1500), "motor_pinion": _p("pinion", "cf", BLACK, cap=5000),
    "motor_shear_pins": _p("fuse", "plastic", FILAMENT), "motor_plate": _p("motor_mount", "pla", GREY, cap=4600),
    "motor_gearbox": _p("motor", "cast", CASTC, cap=4146, tol=0.01), "motor_white_wheel": _p("motor_inside", "plastic", "#e8e6df"), "motor_wheel_pin": _p("motor_inside", "steel", STEEL),
    "motor_disc_screws": _p("motor_inside", "steel", STEEL),
    "drum_coupler": _p("main_gear", "pla", BLUE, cap=13000), "drum_shaft": _p("main_shaft", "cf", BLACK, cap=1200),
    "winch_line_pack": _p("drum", "pack", LINE),
    "frame_ebay": _p("box", "pla", GREY, cap=2600), "frame_ebay_lid": _p("box_lid", "pla", GREY), "frame_ebay_esp_clamp": _p("box", "pla", GREY),
}

DART = {
    "frame": _p("frame", "cf", BLACK, cap=17000, tol=0.02), "tail_plate": _p("tail", "cf", BLACK, cap=1800),
    "cover_top": _p("cover_top", "petg", "#e9eef0", cap=5200), "hatch": _p("hatch", "petg", "#e9eef0"), "cover_belly": _p("cover_belly", "petg", "#e9eef0"),
    "nose": _p("nose", "tpu", ORANGE, cap=4200, tol=0.01), "camera": _p("camera", "plastic", "#121314"),
    "cap_L": _p("cap_L", "cf", BLACK, cap=2600), "cap_R": _p("cap_R", "cf", BLACK, cap=2600),
    "leg_carrier": _p("leg_motor", "cf", BLACK), "deck": _p("tray_low", "cf", BLACK), "deck2": _p("tray_up", "cf", BLACK),
    "cell_pad_1": _p("cells", "tpu", ORANGE), "cell_pad_2": _p("cells", "tpu", ORANGE),
    "righting_leg": _p("leg", "cf", BLACK, cap=6500, tol=0.01),
    "leg_coupler_L": _p("leg", "cf", BLACK, cap=500), "leg_coupler_R": _p("leg", "cf", BLACK, cap=500),
    "cell_1": _p("cells", "wrap", "#19191b"), "cell_2": _p("cells", "wrap", "#19191b"),
    "n20_leg": _p("leg_motor", "brass", "#c9a14a"), "leg_shaft": _p("leg_motor", "steel", STEEL),
    "n20_deploy": _p("deploy_motor", "brass", "#c9a14a"), "deploy_shaft": _p("deploy_motor", "steel", STEEL),
    "coupler_L": _p("drill_L", "cf", BLACK, cap=1300), "coupler_R": _p("drill_R", "cf", BLACK, cap=1300),
    "contacts_front_spring": _p("cells", "steel", STEEL), "contacts_mid_strip": _p("cells", "steel", STEEL), "contacts_rear_plate": _p("cells", "steel", STEEL),
    "jst_loop": _p("tail", "plastic", "#ece9e0"), "jst_charge": _p("tail", "plastic", "#ece9e0"), "jst_plug": _p("tail", "plastic", "#e9e4d4"),
    "antenna": _p("tray_low", "wire", "#121212"), "xiao_antenna": _p("tray_up", "pcb", "#b0801c"), "capacitor": _p("tray_low", "wrap", "#1f2f6e"),
    "screws": _p("frame", "steel", STEEL, cap=3400, tol=0.006), "inserts": _p("frame", "brass", BRASS, cap=1700, tol=0.006),
    "drill_lead_L": _p("drill_L", "wire", "#c01212", cap=900), "drill_lead_R": _p("drill_R", "wire", "#c01212", cap=900),
    "drill_lead_L_span": _p("drill_L", "wire", "#c01212", cap=1100), "drill_lead_R_span": _p("drill_R", "wire", "#c01212", cap=1100),
}
for s in "LR":
    d = "drill_leg_" + s
    DART[d] = _p("drill_" + s, "cf", BLACK, cap=3600)
    DART[d + "_auger"] = _p("auger_" + s, "pla", ORANGE, cap=8500, tol=0.015)
    DART[d + "_motor"] = _p("drill_" + s, "steel", STEEL)
    DART[d + "_shaft"] = _p("drill_" + s, "steel", STEEL)
    DART[d + "_nut"] = _p("auger_" + s, "brass", BRASS)
    DART[d + "_wire"] = _p("drill_" + s, "steel", STEEL, cap=500)
    DART[d + "_lead"] = _p("drill_" + s, "wire", "#c01212", cap=400)


# to which piece a screw or insert of the launcher belongs (it moves away together with it)
SCREWS = [("rail", "rail"), ("gear axle", "axle"), ("bumper", "bumpers"), ("spring pin yoke", "yoke"), ("spring pin front", "rail"), ("lever", "levers"), ("third lever", "levers"),
          ("launcher foot y 184", "side_l"), ("launcher foot y 96", "side_r"), ("foot 0", "side_l"), ("foot 1", "side_r"), ("winch frame", "winch_frame"), ("rear", "winch_frame"), ("winch gear", "winch_gear"),
          ("gear bar", "idler_bar"), ("soft finger", "fingers"), ("box tab", "box"), ("box lid", "box_lid"), ("gear stand", "stand"), ("stand", "stand"), ("motor", "motor_mount"),
          ("yoke", "yoke"), ("bushing", "winch_frame"), ("plate", "motor_mount"), ("cover", "motor_mount")]


def owner(k):
    return next((g for a, g in SCREWS if k[2:].startswith(a)), "deck")
