"""GrappStar base station: every shared number (single source of truth).

Units: mm, deg, N, N m, s, kg unless a name says otherwise.
Owner: the coordinator. Workers read it and never edit it; request changes in your REPORT.md or NOTES.md.
STATUS: v1.3.8 (3 Nov 2026, 13:00 Sydney; 1.2.4 adds LAUNCH axis_z 0, sleeve_y0 111, rail_y 140; 1.2.5 adds DRUM n20 train 12:1, 8.1 deg/s; 1.2.6 TIMELINE carries mode (collar) and drum_pos; 1.2.7 D36 line guide, D39 tow cap, TIMELINE dog phase; 1.2.8 D40 aim trip 3 A, SW_ARM open at home, launcher as built; 1.2.9 D41 fly-in, D42 tension offset -3.0, carriage 85.8 g as built; 1.3.0 D43 pulleys + dart-side tow law + cap 60 N, D44 shear pin print, cock 425; 1.3.1 drive gear face 11, carriage 80.5 g; 1.3.2 path gain 1.30, dart law 13.1/-2.3, cap 55 N, drum as built, TIMELINE at real drum speed; 1.3.3 unload jog 6 deg; 1.3.4 ASSEMBLY_STAGES; 1.3.5 TIMELINE rail_low after the flight (D45), no lower at the end; 1.3.6 drum stage bands per cad-drum; 1.3.7 ASSEMBLY_STAGE_OVERRIDES for unstaged steps, launcher band 190-204; 1.3.8 final cross-check: WIPER boss_face_y -10 (D48), DRUM code_edges as built, big gear full layer plane face 11, splitter sun plane 170..182, spring fallback hole set F 256.5, SW_ARM window as built; 1.5.0 D50 reel unit on a deck extension behind the launcher: capstan along X in the rail plane y 140, one 693ZZ pulley at the rail rear, free spool d40/d62 x 20 with LIGHT 0.25 N, REEL_UNIT block). Binding with base/spec/BASE_SPEC.md and base/spec/DECISIONS.md.
The architecture blocks below hold the INTERFACE numbers (where two owners must agree) and the module placements.
Each owner keeps its internal geometry in its own module and maps these numbers explicitly (read with defaults).
Code against the names; never hard-code a shared number anywhere else.
"""

import math

VERSION = "1.5.0"

# ------------------------------------------------------------------------------------------------ frame
# World frame: right-handed, Z up, +X = launch azimuth (forward), +Y = left looking forward. Origin on the main axis
# (wiper output = main shaft = rail pivot), y = 0 at the front face of the wiper motor adapter plate; the wiper boss
# face is at WIPER boss_face_y (-10, the plate's rear face, D48).
FRAME = dict(origin="main axis at the wiper adapter plate face", x="forward (launch azimuth)", y="left", z="up",
             main_axis="world Y through the origin")

# ------------------------------------------------------------------------------------------------ printer
BED = (256.0, 256.0, 260.0)            # Bambu X2D single-nozzle build volume
MATERIALS = dict(
    PLA=dict(density=1.24, note="default"),
    PPA_CF=dict(density=1.25, note="loaded gears, keyed shafts"),
)

# ------------------------------------------------------------------------------------------------ bought parts the builder has
WIPER = dict(                          # 12 V car wiper motor, self-locking worm. NOT MEASURED YET: keep interfaces parametric
    measured=False,
    n0_rpm=45.0, stall_nm=15.0, stall_a=18.0, free_a=1.5,
    shaft_d=10.0, shaft_flat=8.0, shaft_thread="M8", shaft_len=20.0,
    boss_face_y=-10.0,                 # D48: world y of the boss face (rear face of the 10 mm motor plate); frame and drum coupler both read it
    # motor frame: origin on the output shaft axis in the boss face plane, +Z along the shaft into the base (world +Y),
    # +X along the gearbox towards the can. Typical car wiper, NOT MEASURED (cad-frame defaults):
    mount_holes=[(-24.0, 38.0, 6.5), (-24.0, -38.0, 6.5), (72.0, 0.0, 6.5)],
    boss_d=16.0, boss_h=8.0,
    body_box=(-38.0, 84.0, -40.0, 40.0, 56.0),     # gearbox x0, x1, y0, y1, depth behind the boss face
    can_d=58.0, can_len=95.0, can_x0=84.0,
    orient_deg=90.0,   # LAYOUT: the motor frame +X points to world +Z (gearbox and can ABOVE the main axis), so the
                       # body stays clear of the wrap cup below it (cup closest point 44 mm from the axis)
    wires=dict(red="+", black="-", green="park switch (never wire it: it may switch +12 V)"),
)
SPRAG = dict(name="CSK20PP", bore=20.0, od=47.0, w=14.0, key=6.0, torque_nm=50.0, rpm_max=6000, qty=2,
             roles={1: "spring cock and fire", 2: "capstan drive"})
B608 = dict(bore=8.0, od=22.0, w=7.0, qty_buying=10)
F693ZZ = dict(bore=3.0, od=8.0, w=4.0, flange_d=9.5, flange_w=0.6)
SPRING = dict(                         # 2 x Century Spring Corp extension spring, Bunnings I/N 0487961
    name="Century C-243 (5/8 x 6-1/2 in x 0.054 in wire)", qty=2, od=16.0, free_len=165.1, wire=1.37,
    # D61: the maker's two limits (302 mm, 38.4 N) and its rate 0.65 lb/in give F = 4.0 N + 0.114 N/mm x stretch. The older guess (7.0 and
    # 0.125) said 44.8 N at 302 mm, 17 % more than the maker. By hand from wire 1.37, coil 14.5, 97 turns: 0.118. Hang test pending.
    k_n_per_mm=0.114, F0_n=4.0, measured=False, k_range=(0.104, 0.124), F0_range=(0.6, 7.0),
    catalogue=dict(max_safe_load_n=38.4, max_deflection_mm=302.0, note="Century rating, about 100k cycles"),
    max_ext=265.0,                     # D30: force at full cock about 40 N (catalogue 38.4 N, low cycle count); was 280
    max_ext_fallback=256.5,            # anchor hole set F, 8.5 mm rearward (cad-launch as built), if the hang test shows a weaker spring
)
LINE = dict(name="Dyneema braid 150 lb", d=1.0, length_m=20.0, break_n=667.0)
N20_WORM = dict(                       # right-angle self-locking worm N20, 12 V, biaxial output (caliper data)
    body=(12.0, 10.0), box_w=9.94, box_h=11.93, len_no_shaft=33.04, shaft_tip_to_tip=29.97, rpm=27.0,
    stall_a_8v=0.18, free_a_8v=0.025,
)
N20_STRAIGHT = dict(                   # Bringsmart, M3 threaded shaft
    body=(12.0, 10.0), gearbox_h=11.95, face_to_back=24.27, shaft_d=2.84, shaft_len=56.03, rpm=100.0,
)
DART = dict(                           # KEDGE v30 (kedge/out30, kedge/CLAUDE.md section 5)
    hull_d=42.0, hull_len=152.0,
    folded_bbox=dict(x=(0.0, 166.7), y=(-40.3, 40.3), z=(-21.0, 75.8)),   # dart frame: nose tip x = 0, belly z = -21
    belly="plain cylinder d 42 along x: the launcher cradle surface; legs stow on top and flanks",
    mass_kg=0.279,                     # 264 g printed + bought, plus 15 g nose ballast
    tether="tail cap, two d 4.2 holes", flies="nose first",
)
BOARDS = dict(                         # base electronics (sizes to confirm in the frame worker's model)
    esp32s3_devkitc1=dict(note="ESP32-S3-DevKitC-1-N8"),
    bts7960=dict(note="BTS7960 dual half-bridge module"),
    as5600=dict(note="Adafruit AS5600 STEMMA QT (ADA6357)"),
    drv8833=dict(size=(20.31, 12.70, 7.19), note="Pololu 2130, VM max 10.8 V"),
    mp1584=dict(size=(22.26, 16.96, 3.98), note="buck, needed to feed the DRV8833 from the 3S"),
)
BATTERY = dict(cells=3, v_full=12.6, v_nom=11.1, mah=5200, fuse_a=20)

# ------------------------------------------------------------------------------------------------ architecture (BASE_SPEC.md)
# Angle convention in the x-z plane: deg from +X toward +Z (0 = forward, 90 = up, 270 = straight down).
def _polar(r, deg):
    return (round(r * math.cos(math.radians(deg)), 3), round(r * math.sin(math.radians(deg)), 3))

_CAP_R, _CAP_DEG = 72.1, 255.0              # capstan axis: REEL gear m2 50T + capstan gear m2 22T, +0.1 fit
_CAP_X, _CAP_Z = _polar(_CAP_R, _CAP_DEG)   # (-18.661, -69.643)

LAYOUT = dict(
    deck_top_z=-165.0,                      # D2: main axis 165 above the deck top
    footprint=dict(x=(-160.0, 255.0), y=(-95.0, 220.0), note="target for the main deck; cad-frame reports the real one. D50: a bolt-on extension tile carries the reel unit behind x -164 (REEL_UNIT deck_extension)"),
    # every rotating axis: owner, origin (world), axis direction, axial range (world y unless stated), notes
    axes=dict(
        main=dict(owner="cad-drum", origin=(0.0, 0.0, 0.0), axis=(0, 1, 0), y=(0.5, 201.5),
                  note="wiper output = main shaft = rail pivot; the launch sleeve (cad-launch) is coaxial on its d12 spigot"),
        drum=dict(owner="cad-drum", origin=(60.0, 0.0, -112.0), axis=(0, 1, 0), y=(1.0, 142.0),
                  note="front-below: clear of the big gear sweep (lowest z about -44) and of the reel gear zone (x <= 8)"),
        capstan=dict(owner="cad-reel", origin=(_CAP_X, 0.0, _CAP_Z), axis=(0, 1, 0),
                     note="D50: the old capstan axis, 72.1 from the main axis at 255 deg, now carries the cup gear (meshing "
                          "cad-drum's wrap idler), the bus gear c1 and the cup shaft K (cad-reel frame R); the capstan "
                          "itself is in the reel unit (reel_unit_capstan)"),
        reel_unit_capstan=dict(owner="cad-reel", origin=(-294.6, 140.0, 85.7), axis=(1, 0, 0),
                               note="D50: capstan in the reel unit on the deck extension behind the launcher, axis along +X "
                                    "in the rail plane y 140, cup and axial eyelet in front (REEL_UNIT)"),
        aim_crank=dict(owner="cad-launch", origin=(58.0, 195.0, -100.5), axis=(0, 1, 0),
                       note="worm wheel = crank in cad-launch's aim housing (planes about y 186..225), confirmed by cad-launch"),
    ),
    # main axis stack (world y = s from the adapter face). Owners may move a part within its band and must report it.
    stack=[
        dict(y=(0.5, 46.0), part="drum_coupler: coupler hub on the wiper shaft (the hub reaches back to y -5 inside the puck bore, D48), printed PLA shear pin d4 at r 13 (D8, about 5 N m, 6 spares), outer coupler", owner="cad-drum"),
        dict(y=(40.0, 48.0), part="TAKE-UP BUS gear m1.5 50T face 8 on the outer coupler (D15), downstream of the shear pin, upstream of the dog", owner="cad-drum"),
        dict(y=(50.5, 62.5), part="REEL output gear m2 50T face 12, on a journal on the outer coupler; dogs to y 69.5 (as built)", owner="cad-drum"),
        dict(y=(72.0, 98.0), part="dog collar at NEUTRAL (stroke 7 each way); fork groove y 82..88", owner="cad-drum"),
        dict(y=(100.5, 111.0), part="LAUNCH dog ring, bolted to the launch sleeve flange (face at y 111); its joint follows the sleeve", owner="cad-drum"),
        dict(y=(111.0, 193.0), part="LAUNCH sleeve: flange, rail cheek journals, drive gear 26T m2.5 on sprag #1 (y 142.5..158.5), splitter sun (y 170..182)", owner="cad-launch"),
        dict(y=(187.0, 193.0), part="sleeve outboard bushing with the thrust face, in cad-launch's AIM HOUSING (stands on the deck; no frame seat on the sleeve)", owner="cad-launch"),
        dict(y=(106.0, 198.5), part="main shaft d12 spigot through the launch sleeve bore (12.35), as built", owner="cad-drum"),
        dict(y=(195.0, 203.0), part="AS5600 magnet cap on the spigot end (edge-on disc or 6 x 2.5 diametric)", owner="cad-drum"),
        dict(y=(204.0, 210.0), part="AS5600 board bracket on the aim housing outer side (chip 1 to 2 mm from the magnet)", owner="cad-launch"),
    ],
    rail_plane_y=140.0,      # drive gear and big gear mid plane; rail body spans about y 95 to 185, above w 35 near the pivot
    reel_frame_R=dict(       # cad-reel's frame R placed in the world (rigid transform)
        origin=(_CAP_X, 33.5, _CAP_Z),      # capstan axis on the FRONT face of the reel wall
        x_axis=(1, 0, 0), y_axis=(0, 0, 1), z_axis=(0, -1, 0),   # R +X = world +X, R +Y = world +Z, R +Z = world -Y
        note="capstan gear plane R Z -29..-17 = world y 50.5..62.5 (meets the REEL gear); cup toward world -y",
    ),
    keep_out=dict(
        rail_sweep="rail body and carriage between 6 (or the retrieve minimum) and 47 deg pitch, for y 95..185: "
                   "behind and below the axis down to z about -125 at x about -150..-210, and the big gear down to z -45 in front",
        wiper_body="gearbox and can above the axis (WIPER.orient_deg), y -56..0, plus the can along +z",
        line="D50: the line from the spool through the cup eyelet, straight to the one 693ZZ pulley at the rail rear end, then along "
             "the rail to the dart tail, all in the rail plane y 140 (REEL_UNIT)",
        reel_unit="D50: the reel unit sweep is fixed (nothing of it moves with the rail); the rail rear reaches world x -228 "
                  "(pitch 22), the cup eyelet sits at x -240.6",
    ),
)

DRUM = dict(
    owner="cad-drum",
    order="LAUNCH / NEUTRAL / WRAP / (park WRAPPED in N_TO_R) / REEL (D16, D22)",
    code_edges=(6.0, 34.0, 50.0, 62.0, 302.0, 342.0),   # drum deg where the code bumps switch, as built (_drum_kin arcs, drum_table.json); firmware edgeDeg
    # v1.0 zone table with cad-drum's forced deviations (drum_NOTES v4 section 0); drum deg, forward = toward REEL
    zones=[
        dict(name="LAUNCH", deg=(-4.0, 8.0), collar="LAUNCH", clutch="LIGHT", cup="locked home"),
        dict(name="L_TO_N", deg=(8.0, 32.0), collar="ramp", clutch="LIGHT (clutch ramps to FIRM over 30..40, after the collar shift)", cup="locked"),
        dict(name="NEUTRAL", deg=(32.0, 50.0), collar="NEUTRAL", clutch="FIRM from 40", cup="locked"),
        dict(name="WRAP_PREP", deg=(50.0, 62.0), collar="NEUTRAL", clutch="FIRM to LIGHT", cup="lock releases at 62 (as built)"),
        dict(name="WRAP", deg=(62.0, 302.0), collar="NEUTRAL", clutch="LIGHT", cup="7 turns (4 pinion turns x 42/24), ends at home"),
        dict(name="N_TO_R", deg=(302.0, 340.0), collar="NEUTRAL until 318, then ramp to REEL", clutch="LIGHT to FIRM 302..312", cup="locked home"),
        dict(name="REEL", deg=(340.0, 352.0), collar="REEL", clutch="FIRM", cup="locked"),
    ],
    targets=dict(LAUNCH=0.0, NEUTRAL=41.0, WRAP_PARK_START=56.0, WRAP_WINDOW=(62.0, 302.0), WRAPPED=314.0, REEL=347.0),
    # park angles avoid code edges: 56 is mid WRAP_PREP; 314 is in N_TO_R with the clutch FIRM, the cup locked and the
    # collar still NEUTRAL (ramp starts 318): a 30 percent rate error lands 310.4..317.6
    end_stops=(-4.0, 352.0),   # 356 deg of travel; the 4 deg unreachable gap keeps the code ramps from aliasing
    code_contacts=("SW_DRUM_A", "SW_DRUM_B", "SW_DRUM_C"),
    codes=dict(LAUNCH="100", L_TO_N="110", NEUTRAL="010", WRAP_PREP="011", WRAP="001", N_TO_R="101", REEL="111"),
    # bits A B C, 1 = contact closed; Gray order; 000 = broken common wire (fault DRUM_SENSOR)
    dog_contacts=("SW_DOG_L", "SW_DOG_R"),   # collar engaged LAUNCH / REEL; checked during every move: the wrap window is
                                            # never entered with either closed
    unload_jog_deg=6.0,        # before any shift out of LAUNCH or REEL (dog play +-8; stopped early on a 0.8 A current rise)
    fault_rules=dict(from_REEL_or_N_TO_R="the drum HOLDS where it is (D27, MODE err DRUM_HELD), never NEUTRAL (that would run back through the wrap window and unwrap under tow); the operator unwraps when safe",
                     boot_in_WRAP="stop and report", REEL_jog="forward only (sprag #2)"),
    wrap_turns=7,
    wrap_train=dict(segment_pinion_turns=4, idler_out=dict(module=1.5, teeth=42, face=8.0), cup_gear=dict(module=1.5, teeth=24),
                    centre_idler_cup=49.6, plane_y=(68.5, 75.8), idler_face_as_built=7.3, idler_axis_xz=(16.24, -104.88)),
    n20=dict(axis_xz=(99.9, -78.5), note="motor pointing up; cad-drum sizes the ratio with at least 2x margin (FIRM 5 N, D24)",
             pinion=dict(module=0.8, teeth=10), drum_gear=dict(module=0.8, teeth=120), ratio=12.0,
             stall_nm_est=0.22, stall_nm_design=0.20, drum_deg_per_s=8.1, supply_v=9.0,
             peak_drum_load_nm=0.92, stall_nm_min_needed=0.171, note_ratio="cad-drum as built (drum_NOTES sections 3 and 9); physics and firmware read these"),
    magnet_face_y=201.5,        # D23: magnet cap y 195..201.5 on the spigot end (spigot to y 198.5)
    index_cam_bumps=6,          # D12
    sw_index_mount="on drum idler post 2 (block on the +x side, screwed to a strut); index cam at s 33.5..38.5, base r 26 (cad-drum 13:45)",
    torque_limiter_nm=5.0,      # D8 / D26
    shear_pin_print="lying down (pin axis flat on the bed) so the shear plane cuts across layers; a layer line on the shear plane slips at 2.5 to 3.3 N m, the same as the cock and tow torques (D44)",
    bus=dict(module=1.5, teeth=50, face=8.0, plane_y=(40.0, 48.0), meshes="cad-reel c1 46T m1.5 at 72.1",
             overdrive_total=2.5, note="D15/D25: no drag brake (the swing idler stays engaged under payout)"),
    reel_output=dict(module=2.0, teeth=50, face=12.0, plane_y=(50.5, 62.5)),
)

LAUNCH = dict(
    owner="cad-launch",
    axis_z=0.0,          # world z of the main axis = LAYOUT axes main origin z (the world origin is ON the main axis)
    sleeve_y0=111.0,     # world y of the launch sleeve flange face (meets the dog ring 100.5..111, D23)
    rail_y=140.0,        # world y of the rail / dart centre plane (= LAYOUT rail_plane_y)
    line_guide_u=-200.0,  # D36: last line guide BEHIND the rail rear end on the dart axis (rail coords mm: u along the rail, 0 at the pivot)
    line_guide_w=85.0,    # D36: so the pulley-to-tail path only gets longer during the stroke (no slack, no snatch)
    carriage_mass_target_g=70.0,  # D36: printed carriage at most 70 g (physics: 100 g costs about 0.4 m and overloads the stop)
    carriage_mass_g=80.5,         # as built (cad-launch 14:28, printed set); physics uses this over the target
    drive_gear=dict(module=2.5, teeth=26, face=11.0, y=(147.5, 158.5), sprag_centre_y=152.0, note="on sprag #1 (inside, keyed), coaxial on the launch sleeve; face 11 for SF 1.5 at the 5 N m shear pin (physics, cad-launch 14:28)"),
    big_gear=dict(module=2.5, teeth=40, present=27, centre_from_pivot=82.6, as_built="sector layer 27 teeth (rack) + full 40T layer face 11 (drive gear), cad-launch 14:28", layers=dict(sector=(134.0, 146.0), full=(147.5, 158.5)),
                  note="two layers: a sector layer meshes the rack (last tooth relieved, the one before 30 percent taller), a full "
                       "40T layer meshes the drive gear so every cock can start (D23)"),
    wiper_turns_per_shot=40.0 / 26.0,
    stroke=240.9,          # as built (cad-launch 13:30); was 241.2
    spring_preload=23.8,        # D30: extension at HOME = SPRING.max_ext 265 - stroke 241.2
    spring_ext_full=265.0,
    spring_preload_fallback=15.6,  # anchor hole set F for SPRING.max_ext_fallback 256.5 (256.5 - stroke 240.9)
    second_pair_provision=True, # D5
    spring_guard=True,          # D33: printed guard over both springs (hooks near their rating)
    stop=dict(travel_min=19.0, peak_force_max=300.0,
              note="D6/D26: about 2.8 to 3.3 J per shot; a linear printed PLA flexure needs about 19 mm; TPU pads only if the builder gets TPU"),
    carriage_mass_target_kg=0.060,
    sleeve=dict(od_at_sprag=20.0, key="integral rib 6 wide", wall_min=3.8, spigot_bore=12.35, y=(111.0, 193.0), note="D13, D23"),
    rail_walls_y=(112.0, 168.0), springs_y=(94.0, 186.0), cheeks_y=((123.0, 131.0), (159.5, 167.5)),
    flight=dict(range_m=4.7, apex_m=1.2, pitch_deg=34.0, t_flight_s=0.85, note="for the sim; physics on params 1.5.0 (D50): 4.70 m at 34 deg with the fixed LIGHT 0.25 N brake and the D50 payout path (gain 1.32, take-up chain inertia)"),
    never_fire_without_tether=True,   # D11
)

AIM = dict(
    owner="cad-launch",
    pitch_min=6.0, pitch_max=47.0,
    wiper_deg_per_aim_cycle=3600.0,           # 10 backward wiper turns per full crank cycle
    rising_wiper_deg=1600.0,
    # full cycle: (backward wiper deg from the LOW dead point, rail pitch deg); rising to 1600, falling back to 3600
    table=[(0, 6.01), (100, 6.24), (200, 6.93), (300, 8.12), (400, 9.83), (500, 12.10), (600, 14.93), (700, 18.32),
           (800, 22.22), (900, 26.50), (1000, 30.98), (1100, 35.39), (1200, 39.42), (1300, 42.76), (1400, 45.19),
           (1500, 46.62), (1600, 47.06), (1700, 46.59), (1800, 45.37), (1900, 43.52), (2000, 41.20), (2100, 38.54),
           (2200, 35.64), (2300, 32.59), (2400, 29.49), (2500, 26.39), (2600, 23.36), (2700, 20.46), (2800, 17.72),
           (2900, 15.19), (3000, 12.91), (3100, 10.91), (3200, 9.21), (3300, 7.85), (3400, 6.85), (3500, 6.23),
           (3600, 6.01)],
    solver="use the whole table range 6..47; min range about 2.9 m (at 6 deg); prefer the higher pitch when two solutions exist",
    holds_by="printed self-locking worm (single start, lead about 5 deg)",
    one_way="swing-arm splitter (pawl-free), engages on BACKWARD wiper turns",
    aim_only_at_home=True,
)

REEL = dict(
    owner="cad-reel",
    capstan=dict(d=40.0, gear=dict(module=2.0, teeth=22, face=12.0),
                 backstop="sprag #2 on the capstan tube in the reel unit (wind-in only, D50)",
                 note="D50: the 22T m2 gear sits on countershaft C (frame R), driven by the REEL gear through the 41T idler; "
                      "bevel 20:20 into lane C, rear train 20T / 58T idler / 20T onto the capstan tube: ratio still 50/22"),
    capstan_ratio=50.0 / 22.0,                # capstan turns per main shaft turn (D50 train keeps it)
    wraps=7,
    clutch=dict(LIGHT_line_n=0.25, FIRM_line_n=5.0, LIGHT_nmm=6.75, FIRM_nmm=135.0,
                convention="line tension at the design pack radius r 27.0 mm (about 2 m out) of the d40 / d62 spool; the clutch "
                           "hub drives the spool 1:1 (hub 28T / T2 28T, two 1:1 bevels, 16T / 34T idler / 16T)",
                note="D7, D24, D49, D50: LIGHT is a FIXED 0.25 N anti-overrun drag (payout, cock take-up), FIRM 5 N for tidy and the "
                     "final approach; set by cad-drum's brake track through cad-reel's bar, crank and rocker at the clutch hub "
                     "(front, frame R), fail-safe LIGHT"),
    storage=dict(core_d=40.0, flange_d=62.0, width=20.0, bearings="2 x 608 (spool shaft in the reel unit cheeks)", shroud=False,
                 two_piece=False,
                 note="D50: free spool keyed on the spool shaft in the reel unit, axis along world Y, pack y 130..150 in the rail "
                      "plane; the line leaves the pack top on the low-aim line through the cup eyelet"),
    take_up=dict(c1=dict(module=1.5, teeth=46, face=6.0), swing_idler=dict(module=1.5, teeth=30),
                 reel_gear=dict(module=1.5, teeth=20), disk_ratio=2.5, drag_brake=False,
                 note="D25 / D50: compound c1 free on the stationary A0 sleeve meshes the bus 50T; the swing idler rides c1's hub "
                      "and drives the reel gear 20T (clutch disk 2.5 x wiper) on forward turns; the clutch hub drives the spool "
                      "1:1 through T2, lane T and T3 (REEL_UNIT rear_trains t)"),
    tow_limit_n=50.0,                         # firmware default
    tow_limit_max_n=55.0,                     # D39/D46/D50: tension AT THE DART; path gain 1.18 keeps 0.8 x the pin above 60 N: cap stays 55
    path_gain=1.18,                           # D50: capstan/dart at the 6 deg tow pitch: ring-to-groove bend (plain eye) and the lip roller; the rail-rear pulley is straight at 6 deg
    payout_gain=1.32,                         # D50: spool/dart in flight at 20..47 deg: eyelet exit bend about 72 to 80 deg (plain mouth), rail-rear pulley (693ZZ); 1.06 at 6 deg
    tow_tension_model=dict(n_per_a=14.4, offset_n=-2.5, at="dart", capstan_n_per_a=17.0, capstan_offset_n=-3.0,
                           note="D50: dart-side line N = 14.4 x (I - I_free) - 2.5 (capstan side 17.0 / -3.0 through the unchanged 50/22 ratio, D42, divided by path_gain 1.18); tow_limit_n means the DART side; recalibrate with the luggage scale at the line end"),
    current_trips_a=dict(aim=3.0, backward_launch=3.0, reel_in=5.0, cock=6.5, tow=6.5, blank_ms=50, hold_ms=30, note="D8/D33/D40: every backward wiper run in LAUNCH (aim, decock, backward jog) drives the aim train: 3 A"),
    line_speed_mps=dict(free=0.21, at_50n=0.14),
    pulleys="D50: one 693ZZ printed pulley at the rail rear end (the old top pulley); no other pulley on the line",
    cup_gear=dict(module=1.5, teeth=24, note="driven by cad-drum's wrap idler output 42T m1.5 (4 pinion turns = 7 cup turns); D50: the K riser, bevel and rear train are all 1:1"),
    eyelet=dict(r=26.0, bore_d=2.8, mouth_d=4.0, note="D49/D50: the v7 ring hole turned axial at radius 26, lug in front of the cup face; ring at the cup BOTTOM at home"),
    line_path_hook="reel.line_path(P, S): spool pack top -> cup eyelet -> floor segment to the rail-rear pulley; launch.line_path continues over the pulley to the dart",
)

# ------------------------------------------------------------------------------------------------ D50 reel unit
# World frame. The low-aim line (rail at 6.01 deg, the crank LOW dead point) is the rail-frame line w 84.6 (dart axis,
# top of the rail-rear pulley) extended behind the rail: the capstan exit (axial cup eyelet) sits ON it, so the floor
# segment is straight at the tow pitch. Rail frame: x = u cos p - w sin p, z = u sin p + w cos p.
REEL_UNIT = dict(
    owner="cad-reel (reel unit, lanes, front gears), cad-frame (deck extension tile), cad-launch (rail-rear pulley)",
    low_pitch=6.01, eyelet_u=-233.0, line_w=84.6, line_y=140.0,
    eyelet=(-240.6, 140.0, 59.7),            # world, front mouth of the axial eyelet (cup ring at the bottom, cup home)
    capstan_axis=(140.0, 85.7),              # world (y, z); axis +X; cup in front, drum, P1 with sprag #2, gear planes, P2
    lanes=dict(c=(7.0, 7.0), k=(5.0, 36.0), t=(0.0, -55.24),
               note="world (y, z) of the three shafts along X from the front gears to the reel unit: C (capstan, d12), K "
                    "(cup, d8), T (take-up, d8)"),
    front=dict(c_axis=(-150.0, 7.0), c_idler_teeth=41, k2_axis=(-100.0, 36.0), t2_deg=160.0, riser_plane_y=(23.5, 28.5),
               riser=dict(module=1.5, teeth=(30, 34, 30, 30), note="K riser: cup shaft gear 30T, idlers 34T and 30T, K2 30T (1:1)"),
               note="frame R gears in front of / behind the reel wall: C (22T m2 in the REEL plane, bevel m2 20:20 in front), "
                    "K2 (riser gear and bevel m1.5 18:18), T2 (28T meshing the 28T clutch hub, bevel m1 20:20)"),
    rear_trains=dict(c=dict(module=2.0, teeth=(20, 58, 20), face=8.0), k=dict(module=1.5, teeth=(20, 76, 20), face=5.0),
                     t=dict(bevel=(1.0, 20, 20), spur=(1.5, 16, 34, 16), note="T3 16T, idler 34T, spool shaft 16T: light, the whole take-up chain turns with the spool in payout"),
                     note="C plane in front of the K plane; the I_c axle sits in P1, the I_k axle in P2"),
    spool=dict(axis_xz=(-369.5, 18.51), pack_y=(130.0, 150.0), drive_inertia_gmm2=9000.0,
               note="clutch hub, friction disc, T2, bevels, lane T, T3 and the rear gears turn with the spool in payout (about 9000 g mm2 at spool speed, the spool itself about 19000 full)"),
    deck_extension=dict(x=(-412.0, -164.0), note="bolt-on deck tile behind the existing deck (dovetails, heat-set inserts, M3 to "
                                                 "the rover like the other tiles); the launcher stays where it is"),
    bends=dict(pulley_deg=dict(p6=0.0, p20=92.0, p34=114.0, p47=125.0), eyelet_exit_deg=dict(p6=0.0, p20=72.0, p34=80.0, p47=78.0),
               note="D50 as built: the reel unit is close behind the rail, so the rail-rear pulley moves 150 mm up and down "
                    "with the aim and the floor segment steepens; at the 6 deg tow pitch everything is straight"),
)

FRAMEWORK = dict(
    owner="cad-frame",
    deck_z=-165.0,                            # cad-frame's name for the deck top
    motor_side=-1,                            # the wiper sits on the -y side of the adapter plate
    ebay=dict(x=(110.0, 240.0), y=(-70.0, 60.0), note="on the deck in front of the drum; USB to the Jetson reachable"),
    camera=dict(model="Razer Kiyo X", pos=(150.0, -50.0, 100.0), pitch_deg=-10.0, look="+X",
                note="D18: bore-sighted to the launch azimuth; cad-frame sets the final pose"),
    rc832=dict(note="holder with the antenna up and clear of metal (D18)"),
    rover_mount="flat deck with an M3 hole grid; the deck is its own drill template",
)

SWITCHES = dict(
    # printed contacts: an M3 screw head touching an M3 nut, wired to a GPIO with the internal pull-up, closed = LOW.
    # fw-base owns the final table (firmware/base/grappstar_base/pins.h); these match it.
    SW_DRUM_A=dict(owner="cad-drum", closes="drum code bit A", gpio=10),
    SW_DRUM_B=dict(owner="cad-drum", closes="drum code bit B", gpio=11),
    SW_DRUM_C=dict(owner="cad-drum", closes="drum code bit C", gpio=12),
    SW_DOG_L=dict(owner="cad-drum", closes="collar engaged with the LAUNCH dog ring", gpio=13),
    SW_DOG_R=dict(owner="cad-drum", closes="collar engaged with the REEL gear", gpio=14),
    SW_INDEX=dict(owner="cad-drum", closes="6-bump index cam on the main shaft (no-magnet fallback, D12)", gpio=35),
    SW_N20=dict(owner="cad-drum", closes="N20 engaged (open = hand lever latched out)", gpio=47),
    SW_HOME=dict(owner="cad-launch", closes="carriage on its front stop (rail lever pressed by a foot under the spring arm)", gpio=21),
    SW_GAP=dict(owner="cad-launch", closes="big gear in its toothless gap (cam arc on the big gear, switch on the right cheek)", gpio=39),
    SW_RAIL_LOW=dict(owner="cad-launch", closes="rail at minimum pitch (cam on the aim crank)", gpio=40),
    SW_SEATED=dict(owner="cad-launch", closes="dart tail against the pusher (rail lever via a carriage plunger, no wires on the carriage)", gpio=41),
    SW_ARM=dict(owner="cad-reel", closes="CLOSED while the wrap cup is away from home; OPENS for about -6 to +8 deg at home (lever drops into a notch on the cup gear track); firmware home = open", gpio=42),
    AS5600=dict(owner="cad-drum (magnet cap) + cad-launch (bracket)", i2c=dict(sda=8, scl=9)),
    BTS7960=dict(rpwm=4, lpwm=5, r_en=6, l_en=7, is_adc=1, note="10 k pull-downs on R_EN and L_EN"),
    DRV8833=dict(ain1=15, ain2=16, slp="NOT WIRED (D9)"),
    HX711=dict(dt=17, sck=18, optional=True),
    VBAT=dict(adc=2, divider="100 k / 22 k"),
    free_gpio_note="GPIO38 drives the RGB LED on DevKitC-1 v1.1: not used for contacts",
)

# Mission timeline for the audit, the sim and the firmware tests: (name, seconds, text, targets eased to at the end).
# S keys: wiper_deg (multi-turn, + = forward: main shaft, coupler, bus gear and collar ALWAYS follow it),
# sleeve_deg (launch sleeve + LAUNCH dog ring: changes only while the collar is in LAUNCH, frozen otherwise),
# reel_deg (REEL output gear: changes only while the collar is in REEL; capstan = reel_deg x 50/22),
# drum_deg, aim_deg, cock (0..1), fired (0/1), wraps (0..7),
# line_out_m, dart_flight (0 on the sled .. 1 landed), dart_return (0 at the landing point .. 1 seated again).
# ------------------------------------------------------------------------------------------------ assembly order
# One global order for the generated assembly steps (tools.steps sorts by step["stage"]). Each owner gives every step
# an int stage inside its band; cross-owner constraints are built into the band order. Test-stage-only steps use 900+.
ASSEMBLY_STAGES = dict(
    deck=(100, 109, "cad-frame", "drill the rover, deck tiles, rover mount, heat-set inserts"),
    motor=(110, 119, "cad-frame", "wiper motor on its adapter (bench), motor-side cheek, motor onto the cheek"),
    drum_core=(130, 139, "cad-drum", "bracket A, axle, drum A"),
    drum_idler=(140, 144, "cad-drum", "wrap idler group (the idler posts drop in before the shift rail and the coupler bus gear block them)"),
    main_shaft=(145, 149, "cad-drum", "shift rail, coupler hub on the wiper shaft, shear pin, outer coupler with the REEL gear and washer, index contact (before the reel bus gear c1 and the dog post)"),
    reel_capstan=(150, 159, "cad-reel", "D50 front gears: reel wall, sleeve, bus gear c1, swing idler, cup shaft, cup gear, riser to K2, countershaft C and REEL idler, clutch hub, brake crank, rocker and bar, reel shaft, T2, SW_ARM"),
    drum_shift=(160, 169, "cad-drum", "fork and dog contacts, drum B (keyed), hand lever, bracket B, N20, code switches"),
    main_stack=(170, 179, "cad-drum", "LAUNCH dog ring, magnet cap, dog post"),
    reel_storage=(180, 189, "cad-reel", "D50 reel unit on the deck extension: lane tabs and posts, P1 with sprag #2, capstan tube, lanes C, K, T, cheeks, T bracket, spool, drum, cup, rear trains, P2, line"),
    launcher=(190, 204, "cad-launch", "rail bench sub-assembly (sleeve first), big gear (timed without springs), drive gear and sprag, carriage, stops, contacts, rail-rear pulley (D50), lip roller"),
    aim=(205, 209, "cad-launch", "aim housing, worm, wheel, crank, splitter, lug, conrod"),
    sensors=(210, 219, "cad-sensors", "SW_RAIL_LOW, SW_GAP, AS5600 board"),
    electronics=(220, 229, "cad-frame", "electronics bay, set the buck before wiring the DRV8833, wiring (battery unplugged), camera, receiver, cable anchors"),
    guards=(230, 239, "cad-frame / cad-launch", "gear guards; spring guards go on with the springs at test stage 5"),
    test_stage_only=(900, 999, "all", "steps done only at a test stage (springs: 999)"),
)

# Stage for authored steps whose owner had not set step["stage"] when the build day ended (the owners stopped at the
# usage limit). tools.steps uses these when present, so the generated order follows ASSEMBLY_STAGES.
ASSEMBLY_STAGE_OVERRIDES = dict(
    frame={"Heat-set inserts": 100, "Drill the rover": 101, "Deck on the rover": 102, "Motor plate": 110,
           "Wiper motor on the puck (bench)": 111, "Puck into the plate": 112, "Motor leg": 113, "Can stay": 114,
           "Shafts and trains (other subsystems)": 119, "Electronics bay": 220,
           "Set the buck BEFORE wiring the DRV8833": 221, "Camera, receiver and cable anchors": 222,
           "Wiring and lid": 223, "Gear guards": 230},
    launch={"Launcher 1: print the parts": 190, "Launcher 2: join the rail": 191,
            "Launcher 2b: splice straps and aim lug": 192, "Launcher 3: big gear": 193,
            "Launcher 4: drive gear, sprag #1 and the launch sleeve": 194, "Launcher 5: carriage": 195,
            "Launcher 5b: lip roller": 196, "Launcher 6: carriage stop frames": 197, "Launcher 6b: spring guards": 198,
            "Launcher 6c: stop springs": 199, "Launcher 7: contacts": 200,
            "Launcher 8: time the big gear (fingers clear)": 201, "Launcher 9: rail-rear pulley": 202,
            "Aim 1: aim housing, worm, wheel, crank": 205, "Aim 2: splitter": 206,
            "Aim 3: lug, conrod, rail onto the base": 207, "Launcher 10: wiring (battery unplugged)": 208},
    reel={"Screw the reel wall to the deck": 150, "Sleeve, bus gear, swing arm and swing idler": 151,
          "Cup shaft, cup gear and riser gear": 152, "Riser idlers and K2": 153,
          "Countershaft C and the REEL idler": 154, "Clutch hub": 155, "Brake crank, rocker and bar": 156,
          "Reel shaft into the wall": 157, "T2 take-off": 158, "SW_ARM contact": 159,
          "Lane tabs and the lane T front post": 180, "Reel unit: P1, sprag #2, capstan tube": 181,
          "Lanes along the deck": 182, "Cheeks, T bracket, spool and spool shaft": 183,
          "Drum, cup and the C plane": 184, "K plane, P2 and the line": 185},
)

TIMELINE = [
    ("load", 2.0, "Dart seated on the sled, drum in LAUNCH, rail low, line taut.",
     dict(wiper_deg=0.0, sleeve_deg=0.0, reel_deg=0.0, drum_deg=0.0, aim_deg=6.0, cock=0.0, fired=0, wraps=0, line_out_m=0.0, dart_flight=0.0, dart_return=0.0, anchored=0, mode="LAUNCH", drum_pos="LAUNCH")),
    ("aim", 4.0, "Wiper backward: the crank-rocker lifts the rail to 36 deg; the worm holds it.",
     dict(wiper_deg=-1120.0, sleeve_deg=-1120.0, aim_deg=36.0)),
    ("cock", 3.0, "Wiper forward: the big gear draws the sled back 241 mm; the take-up winds the slack.",
     dict(wiper_deg=-1120.0 + 425.0, sleeve_deg=-1120.0 + 425.0, cock=1.0)),
    ("fire", 0.5, "The relieved tooth lets go: the sled throws the dart; the big gear resets into its gap.",
     dict(wiper_deg=-1120.0 + 553.8, sleeve_deg=-1120.0 + 553.8, cock=0.0, fired=1, dart_flight=0.05)),
    ("flight", 1.5, "Dart in flight; the line pays off the storage spool against the fixed 0.25 N LIGHT clutch.",
     dict(dart_flight=1.0, line_out_m=5.2)),
    ("rail_low", 4.0, "D45: wiper backward through the rest of the aim cycle: the rail comes down to 6 deg before the wrap, so tow tension cannot push the carriage back.",
     dict(aim_deg=6.0, wiper_deg=-566.2 - 2480.0, sleeve_deg=-566.2 - 2480.0)),
    ("neutral", 8.0, "Unload jog, then the drum goes to NEUTRAL: wiper coupled to nothing.", dict(drum_deg=41.0, mode="NEUTRAL", drum_pos="NEUTRAL")),
    ("wrap", 49.0, "Right after landing, while the line still lies slack: the drum turns the wrap cup 7 times round the capstan.",
     dict(drum_deg=302.0, wraps=7, line_out_m=4.3, drum_pos="BETWEEN")),
    ("wrapped", 2.5, "Drum to the WRAPPED park (314): cup locked, clutch FIRM, collar still NEUTRAL.", dict(drum_deg=314.0, drum_pos="WRAPPED")),
    ("anchor", 4.0, "The dart plants its foot and screws its two drills into the ground.", dict(anchored=1)),
    ("tidy", 3.0, "Wiper forward: the take-up pulls the slack through the free capstan until the line is straight.",
     dict(wiper_deg=-3046.2 + 430.2, line_out_m=4.1)),
    ("reel_engage", 6.5, "Drum into REEL while the wiper creeps forward: the collar drops into the REEL dogs.",
     dict(drum_deg=347.0, wiper_deg=-2610.0, reel_deg=0.0, mode="REEL", drum_pos="REEL")),
    ("tow", 5.0, "Capstan winches the rover toward the anchored dart; sprag #2 holds the load.",
     dict(wiper_deg=-2610.0 + 3600.0, reel_deg=0.0 + 3600.0, line_out_m=1.6)),
    ("release", 2.0, "The base stops (the worm holds the line), then the dart unscrews its drills and lets go.", dict(anchored=0)),
    ("reel_in", 3.0, "Capstan reels the dart in until about 1.5 m remain.",
     dict(wiper_deg=990.0 + 600.0, reel_deg=3600.0 + 600.0, line_out_m=1.3, dart_return=0.3)),
    ("unload", 6.5, "Wiper jogs 6 deg back inside the dog window, then the drum goes back to the WRAPPED park (314): the collar leaves the REEL dogs.",
     dict(wiper_deg=1590.0 - 6.0, drum_deg=314.0, mode="NEUTRAL", drum_pos="WRAPPED")),
    ("unwrap", 47.0, "Drum from the park back through the wrap sector to 62, collar in NEUTRAL; the wiper turns forward slowly and the take-up winds the freed line.",
     dict(drum_deg=62.0, wraps=0, wiper_deg=1584.0 + 1800.0, mode="NEUTRAL", drum_pos="BETWEEN")),
    ("approach", 4.0, "Drum to NEUTRAL; the FIRM take-up pulls the dart tail first onto the sled until SW_SEATED.",
     dict(drum_deg=41.0, line_out_m=0.0, dart_return=1.0, wiper_deg=3384.0 + 1487.8, drum_pos="NEUTRAL")),
    ("to_launch", 8.0, "Drum to LAUNCH: clutch LIGHT, collar into the LAUNCH dogs (a 2 deg alignment creep). Rail already low: ready to aim again.",
     dict(drum_deg=0.0, dart_flight=0.0, dart_return=0.0, wiper_deg=4873.8, mode="LAUNCH", drum_pos="LAUNCH")),
]

# ================================================================================================ D51 MVP
# D51 (8 Dec 2026, base/spec/D51.md, DECISIONS D51): fire-and-reel MVP. One wiper, direction picks the job: FORWARD
# cocks and fires through sprag #1 (D50 launch drive unchanged), BACKWARD reels with a spincast reel geared directly
# to the coupler's 50T bus gear; sprag #2 is the big gear BACKSTOP so backward turns never de-cock. Fixed rail 34 deg.
# The D50 / show paths above stay untouched: the D51 build is selected with the environment variable
# GRAPPSTAR_BUILD=D51 (base/run_all.sh d51 sets it), which overlays the blocks below.
import os as _os

BUILD = _os.environ.get("GRAPPSTAR_BUILD", "D50").upper()

D51 = dict(
    version="1.12.0",
    # ---- firmware keys (fw-base reads exactly these names; the CAD values below are the truth)
    rail_deg=34.0,                       # fixed rail angle (physics: base/out/d51/physics)
    shot=dict(cycle_deg=553.8, home_open_deg=13.5, cock_stop_deg=411.0, release_deg=431.9, full_draw_deg=424.8,
              fire_stop_deg=428.0,
              note="SLEEVE deg (forward) from the big gear REST: first tooth bite at about 3, SW_HOME opens at about 13.5 "
                   "(7 mm of carriage travel; D59: the bumpers press the sled 1 to 3 mm back), cock stop 411 (233 of 240.9 mm drawn, 97 percent: READY), full draw 424.8, "
                   "the plateau to the release at 431.9, rest again at 553.8. The main shaft leads the sleeve by up to "
                   "cock_steps.play_deg (the hex ring's lost motion): every forward run after a backward one turns the "
                   "wiper play_deg before the sleeve moves. FIRE (two stages, no slack at the shot): forward to "
                   "fire_stop_deg (the plateau middle, +-3.5), backward take-up there (the backstop holds full draw), then "
                   "forward through the play (the winch collar screws out in clutch_deg) and on to the release"),
    index=dict(bumps=6, bump_deg=24.0, note="SW_INDEX cam on the coupler: 6 raised lands 24 deg wide (4 deg ramps) every 60 deg"),
    reel=dict(kind="winch", rotor_ratio=30.0 / 20.0, spool_r_empty=20.0, spool_r_full=27.0, line_m=9.0,
              layout="D52 SELF-CLUTCHING DRUM behind the rail's rear end: drum axis along world y, the line leaves the TOP "
                     "of the drum tangentially on the line axis, straight through the pusher hole to the tail knot",
              axis=dict(rail_u=-236.0, rail_y=-1.5, rail_w=57.11, line_w=81.6, eye_u=-236.0,
                        note="D54: the drum centre R_MID (24.5) under the line axis (rail y -1.5, w 81.6, where the "
                             "v37 tail tie holes put the knot), 58 behind the rail's rear end"),
              train=dict(module=2.5, bus=30, idler=26, idlers=3, drum=20, face=12.0, face_bus=8.0,
                         note="D57: main gear's ring 30T m2.5 -> three equal 26T gears in a row on the gear stand's three posts, "
                              "a bar over the posts' ends -> winch gear 20T: drum = 30/20 = 1.5 x the main shaft, same sense (FORWARD "
                              "pays out, BACKWARD winds)"),
              drum=dict(core_r=20.0, groove_w=10.0, flange_r=31.5, flange_t=2.5, mass_g=40.8, inertia_kg_m2=1.76e-5,
                        note="D54: one print, both flanges and the 6 teeth on it; mass and inertia from the CAD "
                             "(winch.py, PPA-CF 1.25 g/cm3, 100 percent); line pack 12 m, packing 1.15 mm2 per mm of line"),
              clutch=dict(thread="2-start right hand, lead 45, 45 deg flanks, d26 / d20 on the PPA-CF drum shaft",
                          travel_mm=5.5, engage_mm=4.5, dogs=6, dog_h_mm=5.0, dog_deg=25.0, clutch_deg=29.33,
                          finger_n=0.88, drag_pad_n=0.53,
                          note="two equal soft TPU fingers rub on the collar and on the drum's flange (pushes by formula, good to a "
                               "factor of 1.5); the collar lags the shaft (finger), so the screw moves it: BACKWARD screws it into the drum's "
                               "6 dogs (wind, tow: the load drives it deeper), FORWARD screws it out against the middle wall "
                               "(the drum is free); clutch_deg = travel / lead x 360 / rotor_ratio wiper deg"),
              peel_n=0.46,                                                   # line pull that turns the free full drum (finger and hub)
              note="D52 winch drum (DECISIONS D52): the screw collar on the drum shaft clutches the drum on BACKWARD and "
                   "frees it on FORWARD; a light rubbing finger on the drum's flange. rotor_ratio = drum turns per main shaft turn "
                   "(wiper_deg in this file always means the MAIN SHAFT; the white wheel turns MOTOR ratio 2.75 times as far, "
                   "the other way round)"),
    tension=dict(k_n_per_a=16.6, offset_n=-1.5, takeup_n=5.0, approach_n=20.0, tow_limit_n=40.0, tow_limit_max_n=50.0,
                 tow_cap_m=dict(n40=2.0, n50=3.5, note="the carriage stays on its front stop only above these dart distances at 40 / 50 N: "
                                                       "the line's turn over the sled's nose pushes it. D61: with THREE springs "
                                                       "(rest force 20.1 N, 0.9 margin). With two (13.4 N) it is 27 N at 2 m and 35 N at 4 m; d51_physics.json tow_push"),
                 note="T_dart = k_n_per_a x (spool_r_full / r_pack) x (I - I_free) + offset_n; k at the FULL drum (9 m of line, r 27): "
                      "D54: main shaft 1.13 N m/A (the guessed motor through 2.75:1), winch drive 0.65 (D58: three greased gears on their posts), drum 1.5, line over the "
                      "sled's smooth nose 1.09 (no roller); the two rubbing fingers are inside I_free; base/physics/d51.py. The "
                      "motor numbers are guesses: calibrate with the luggage scale (MEASURE G9). takeup_n 5 N is only about "
                      "0.3 A above free running: with a weak motor raise it, not lower it"),
    # cock 8 A: full draw with three springs needs about 5.6 A, the filament fuse pins break at about 10.5 A (guessed motor)
    trips_a=dict(cock=8.0, take_up=3.0, tow=6.5, reel_in=5.0, approach=3.0, blank_ms=50, hold_ms=30, tow_avg_ms=200),
    # ---- CAD keys
    pitch_deg=34.0,
    reel_mount=dict(block_u=(-178.0, -166.0), block_w=(19.0, 53.0), half_width=50.0, screws="2 x M3 x 8 from behind through the "
                    "winch frame's front wall into the rail's rear end, two loose square blocks between them take the load",
                    note="D54: the winch frame bolts to the rail's rear end, under the cocked yoke and sled; it stands on a table on its floor"),
    backstop=dict(part="CSK20PP #2 in the big gear hub on a fixed d20 keyed stub", sense="big gear turns forward (cock) only"),
    cock_frac=233.02 / 240.87,           # carriage travel at the cock stop (411) / stroke (release table, 0.567 mm per deg)
    # ---- firmware keys (D51j, D52): the INTERLEAVED cock. The line runs from the drum top to the pusher, so the cock (the
    # pusher towards the drum) leaves line slack. Each step: FORWARD play_deg (the sleeve stands, the winch collar screws
    # out in clutch_deg) then step_deg of sleeve (the carriage draws step_deg x mm_per_deg = slack); BACKWARD clutch_deg (the
    # collar screws back in, the drum stands) then wind the slack (line per wiper deg = rotor_ratio x 2 pi r_pack / 360:
    # 0.76 mm with the full drum), each wind stopping early at tension.takeup_n; 24 steps to the cock stop. 17.1 deg
    # (9.7 mm) keeps the hanging loop clear of every part (tools/tether_check.py; the loop between the drum top and the
    # yoke sags over the rail's rear end). The play left at the start of a forward run equals the backward run before
    # it (up to play_deg), and every backward run first screws the collar in (clutch_deg), so the collar is always fully
    # out before the sleeve moves. Where the collar's dogs meet the drum's dogs tip on tip, the 0.8 mm tip chamfers and the
    # drag pad (it holds the drum against the tip friction, 9.5 against 3.8 N mm) let the collar slide on into the next
    # gap (at most 35 deg of drum).
    cock_steps=dict(step_deg=17.125, mm_per_deg=0.567, play_deg=36.0, clutch_deg=29.33, wind_margin_deg=3.0, wind_duty=0.6,
                    play_duty=0.3, max_slack_mm=9.7, n_steps=24, t_fwd_s=1.0, t_back_s=0.9,
                    note="mm_per_deg: carriage travel per forward sleeve deg (rack on the r 50 pitch circle, 26/40: "
                         "release table, linear to full draw); play_deg: the sleeve's hex ring lost motion (launch.py); "
                         "clutch_deg: the collar's 5.5 mm travel on the lead 45 screw at 1.5; play_duty: PWM through the "
                         "last 10 deg of the play (soft take-up of the play: no knock on the fuse pins); t_fwd_s / t_back_s "
                         "include the 300 ms reversal gap; the main shaft turns about 16 rpm (guessed motor through 2.75:1), so "
                         "48 reversals take about 46 s for the whole cock"),
    spring_guard=False,
    footprint=dict(x=(-185.5, 53.5), y=(-83.0, 196.0)),       # D54 deck: 239 long (one tile), two tiles wide
)
# ------------------------------------------------------------------------------------------------ D53: the real wiper motor
# D53 (22 Dec 2026): the wiper's own output shaft does not turn any more (the builder took the oscillating linkage out); the
# white worm wheel inside the opened gearbox does. A printed cover replaces the steel one, a disc on the wheel drives a
# printed shaft through a floating joint, and a 16T pinion on that shaft drives a 44T gear on the main shaft (2.75 : 1).
# Every number of the motor is a guess from photos until spec/motor_measured.json exists (tools/measure_photo.py solve
# --write spec/motor_measured.json): its keys then replace the ones here and only motor_cover and motor_disc change.
# Frame: seen from above into the open gearbox, origin on the wheel's centre pin, z = 0 on the gearbox rim, +z out.
MOTOR = dict(
    measured=False, source="photos in the background of measurements.pdf",
    rim_d=71.4, rim_dx=-2.8, rim_dy=-1.5,             # gearbox rim circle and its centre from the wheel pin
    ears=[(-40.0, -3.1, 3.2), (23.1, -28.3, 3.2), (5.6, 34.8, 3.2)],     # screw ears: x, y, hole d (two seen, the third guessed)
    wheel_d=55.0, wheel_below_rim=7.0,                # white wheel: outside diameter, its flat face below the rim
    rim_in_d=66.6,                                    # opening of the gearbox (the wall is guessed 2.4 thick)
    pin_d=6.0, pin_below_rim=3.0,                     # steel pin the wheel turns on
    hub_d=0.0, hub_h=0.0,                             # raised ring of the wheel round that pin (0 = flat): height over the flat face
    ears_fixed="own",                                 # how the cover is held: "own" screws, "m3" thread in the ear, "from below" (tools/measure_photo.py)
    crank=True, crank_d=5.5, crank_r=13.7, crank_below_rim=-1.6,         # off-centre steel pin on the wheel (if still there)
    can_d=38.0, can_dir_deg=-117.1, can_offset=24.7, can_len=100.0,      # motor can: axis direction and offset from the pin
    box_depth=24.0,                                   # gearbox depth below the rim (picture only)
    turn_deg=0.0,                                     # the motor turned a little about its wheel, so that its screw holes miss the plate's screws (tools/motor_day.py)
    cover_extra=0.4,                                  # the cover's hollow is that much deeper than the stack needs: thin rings take up what is too loose
    stall_nm=6.0, stall_range_nm=(4.5, 12.0),         # torque of the white wheel when held still: assumed, tested at stage 2
    n0_rpm=45.0, stall_a=12.0, free_a=1.5,            # speed of the wheel, currents (assumed)
    z_pinion=16, z_main=44, module=2.5, ratio=44.0 / 16.0,     # the drive from the motor unit to the main shaft
    shear_pins=2, shear_pin_nm=1.7,                   # pieces of 1.75 mm filament through pinion and shaft; torque each
)
MOTOR_GUESS = dict(MOTOR)                              # what everything printed before the photos was drawn from


def motor_measured(base, d):
    """The guesses `base` with the measured numbers `d` (spec/motor_measured.json) in their place. A name that is not known stops
    everything: a measured size that is silently dropped gives a cover that does not close (that happened to hub_h)."""
    extra = ("source", "fit_mm")
    bad = [k for k in d if k not in base and k not in extra]
    if bad:
        raise ValueError(f"motor_measured.json: unknown {', '.join(bad)}. Known names: {', '.join(sorted(base))}")
    if (d.get("hub_d") or 0.0) > 0.0 and "hub_h" not in d:
        raise ValueError("motor_measured.json: hub_d without hub_h: how high is the raised middle of the wheel?")
    m = dict(base)
    m.update({k: v for k, v in d.items() if k in base})
    m["measured"], m["source"] = True, str(d.get("source", "motor_measured.json"))
    if "crank_d" not in d and "crank" not in d:
        m["crank"] = False                            # measured photos without a crank pin: the disc gets screws only
    return m


_mj = _os.environ.get("GRAPPSTAR_MOTOR") or _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "motor_measured.json")      # the variable: a rehearsal
if _os.path.exists(_mj):
    import json as _json
    with open(_mj) as _f:
        MOTOR = motor_measured(MOTOR, _json.load(_f))

D51["angles"] = dict(release=D51["shot"]["release_deg"], rest=D51["shot"]["cycle_deg"], cock_stop=D51["shot"]["cock_stop_deg"])

if BUILD == "D51":
    VERSION = "1.12.0-D51"
    _R = D51["reel"]
    LAYOUT = dict(LAYOUT)
    LAYOUT["footprint"] = dict(x=D51["footprint"]["x"], y=D51["footprint"]["y"],
                               note="D54: motor plate, gear stand, electronics box (under the rail's rear), the Jetson on the "
                                    "deck front and the launcher's two side plates on two deck tiles; the winch hangs on the "
                                    "rail's rear end, just behind the deck")
    LAYOUT["axes"] = dict(LAYOUT["axes"])
    LAYOUT["axes"].pop("reel_unit_capstan", None)
    LAYOUT["axes"].pop("aim_crank", None)
    _ca, _sa = math.cos(math.radians(D51["pitch_deg"])), math.sin(math.radians(D51["pitch_deg"]))
    _AX = _R["axis"]
    _XD, _ZD = _AX["rail_u"] * _ca - _AX["rail_w"] * _sa, _AX["rail_u"] * _sa + _AX["rail_w"] * _ca
    LAYOUT["axes"]["winch_drum"] = dict(owner="winch", origin=(_XD, 0.0, _ZD), axis=(0, 1, 0), y=(27.0, 164.5),
                                        note="D54 winch shaft (world y): winch gear 27..48, gear wall 49..56, middle wall 84..91, "
                                             "screw 92..115.5 under the collar, drum 115.5..146 (line plane y 138.5), shoulder "
                                             "146.5..154.5, far wall 155.5..162.5")
    _TR = _R["train"]
    _CD = lambda a, b: _TR["module"] * (a + b) / 2.0 + 0.15
    _ZI, _NI = _TR["idler"], _TR["idlers"]
    _A, _B = _CD(_TR["bus"], _ZI) + (_NI - 1) * _CD(_ZI, _ZI), _CD(_ZI, _TR["drum"])
    _DD = math.hypot(_XD, _ZD)
    _XA = (_A * _A - _B * _B + _DD * _DD) / (2 * _DD)
    _H = math.sqrt(_A * _A - _XA * _XA)
    _EX, _EZ = _XD / _DD, _ZD / _DD
    _I1 = (_XA * _EX - _H * _EZ, _XA * _EZ + _H * _EX)
    _I2 = (_XA * _EX + _H * _EZ, _XA * _EZ - _H * _EX)
    _IL = max((_I1, _I2), key=lambda q: q[1])
    for _K in range(_NI):
        _Q = (_CD(_TR["bus"], _ZI) + _K * _CD(_ZI, _ZI)) / _A
        LAYOUT["axes"][f"winch_idler_{_K + 1}"] = dict(owner="winch", origin=(_IL[0] * _Q, 0.0, _IL[1] * _Q), axis=(0, 1, 0), y=(36.0, 48.0),
                                                       note="one of three equal gears 26T m2.5 in a straight row from the main axis, on the gear stand's d20 posts (D57)")
    LAYOUT["stack"] = [
        dict(y=(-8.0, 25.0), part="motor plate and its d26 stub (D53)", owner="motor"),
        dict(y=(2.0, 62.0), part="main gear (drum_coupler): 44T y 2..14, index bumps y 17..22, 30T y 36..48, hex socket", owner="cad-drum"),
        dict(y=(28.6, 125.5), part="main shaft: hex 22 to y 102.9, 45 deg cone, d12 end inside the launch sleeve", owner="cad-drum"),
        dict(y=(48.5, 56.5), part="gear stand plate (its three posts and the index tower reach back to y 25 and 15.5)", owner="winch"),
        dict(y=(92.5, 199.0), part="launch sleeve: hex cup y 92.5..103.5 (36 deg of play), right plate y 104..112, drive gear y 142..159, "
                                   "left plate y 168..176, hex 17 for the hand crank y 187..199", owner="cad-launch"),
    ]
    LAYOUT["keep_out"] = dict(rail="rail fixed at 34 deg", line="from the top of the drum straight along the line axis (rail y -1.5, w 81.6) through the hole in the yoke to the dart's tail (no pulley)")
    SPRAG = dict(SPRAG, roles={1: "spring cock and fire (drive gear)", 2: "big gear backstop (D51)"})
    SPRING = dict(SPRING, qty=3, note="D54: one spring beside each side plate, the third outside the left one (same extension and "
                                      "preload: 265 mm full, D30). Two are certain, the third is not confirmed: everything also "
                                      "works with two (shorter range), start the tests with one")
    LINE = dict(LINE, length_m=9.0)       # D60: 9 m on the winch drum (the longest shot is 4.8 m)
    B608 = dict(B608, qty_buying=0)      # D51 compact: no 608 (the drum shaft runs in printed bushings)
    DART = dict(DART, mass_kg=0.2547, version="v37", folded_bbox=dict(x=(0.0, 160.0), y=(-32.4, 32.4), z=(-21.0, 22.0)),
                tether="a window in the tail face; the line runs round a post in the frame and is tied to itself (v37)")
    AIM = dict(AIM, pitch_min=D51["pitch_deg"], pitch_max=D51["pitch_deg"], fixed=True,
               note="D51: no aim train; the rail angle D51 pitch_deg is cut into the launcher's two side plates (D54)")
    LAUNCH = dict(LAUNCH, spring_guard=False, fixed_pitch=D51["pitch_deg"],
                  carriage_mass_g=152.1,  # D63, from the CAD: sled, yoke and the two spring pins (PPA-CF)
                  flight=dict(range_m=4.79, apex_m=1.25, pitch_deg=D51["pitch_deg"], t_flight_s=0.88, v_muzzle=7.24,
                              note="D61: three springs (14.8 J), KEDGE v37 254.7 g, the winch drum spun up with the dart "
                                   "(7.1 N peak line tension in the stroke), 0.46 N of line drag, 34 deg; with two springs "
                                   "3.5 m at 6.0 m/s, with one 1.7 m at 3.8 m/s (base/out/d51/physics)"))
    REEL = dict(owner="winch", winch=D51["reel"], tow_limit_n=D51["tension"]["tow_limit_n"],
                tow_limit_max_n=D51["tension"]["tow_limit_max_n"], current_trips_a=D51["trips_a"],
                rover_mount=REEL.get("rover_mount", "flat deck"))
    FRAMEWORK = dict(FRAMEWORK, deck_margin=4.0,
                     ebay=dict(x=(-181.5, -57.5), y=(60.0, 184.0), yaw=270.0,
                               note="under the rail's rear half, behind the gear stand; the wire exits face the "
                                    "motor (+x), the USB faces the deck's rear edge"))
    SWITCHES = dict(
        SW_HOME=dict(owner="cad-launch", closes="carriage on its front stop (the tab on the sled presses the right lever)", gpio=21,
                     role="cock reference (opening edge), shot done (closed after the 0.5 s rebound window), cock interlock"),
        SW_SEATED=dict(owner="cad-launch", closes="dart on the pusher, only at HOME (the dart's left motor pod presses the left lever, from about 4 mm before it sits)", gpio=41,
                       role="reload stop, cock and fire interlock"),
        SW_INDEX=dict(owner="winch", closes="each of the 6 bumps on the main gear (60 deg)", gpio=40,
                      role="main shaft angle: cock stop, rest, drum turns for the line count"),
        BTS7960=dict(rpwm=4, lpwm=5, r_en=6, l_en=7, is_adc=1, note="RPWM = FORWARD = cock and fire; LPWM = BACKWARD = take-up, tow, reel, reload. D53: the "
                       "gears turn the direction round, so the white wheel turns the other way than the main shaft; if FORWARD "
                       "turns the main shaft the wrong way, swap the two motor wires"),
        VBAT=dict(adc=2, divider="100 k / 22 k"),
        freed="GPIO 10..16, 35 (octal PSRAM on N8R8 / N16R8: never a contact), 39, 42, 47, 17/18 (HX711); 8/9 (I2C) kept free for a later AS5600 magnet",
    )
    ASSEMBLY_STAGES = dict(
        prepare=(100, 109, "all", "print, brass inserts, drill the rover, deck"),
        launcher=(110, 129, "all", "sprag gears, side plates, rail, sled: the launcher on the deck, no springs"),
        winch=(130, 139, "all", "winch on the bench, onto the rail's rear end, gear stand and its three gears"),
        motor=(140, 149, "all", "drive disc and new cover on the wiper motor, motor plate, small gear, main gear, into the deck"),
        line=(150, 159, "all", "the line on the drum, through the yoke to the dart"),
        electronics=(160, 169, "all", "contacts, electronics box, Jetson and wiring"),
        test_stage_only=(900, 999, "all", "springs (only at the stage that needs them)"),
    )
    ASSEMBLY_STAGE_OVERRIDES = {}
    _CS, _REL, _REST = D51["angles"]["cock_stop"], D51["angles"]["release"], D51["angles"]["rest"]
    _FS, _FULL = D51["shot"]["fire_stop_deg"], D51["shot"]["full_draw_deg"]
    _CK = D51["cock_steps"]
    _PLAY, _CLD = _CK["play_deg"], _CK["clutch_deg"]
    _RT = D51["reel"]["rotor_ratio"]
    _CF = D51["cock_frac"]

    def _rpk(line_out_m):
        """Pack radius (mm) with line_out_m paid out of the 12 m (winch.r_pack)."""
        return math.sqrt(20.0 ** 2 + max(0.0, 12.0 - line_out_m) * 1000.0 * 1.15 / (math.pi * 10.0))

    def _wind_deg(l0, l1):
        """Drum deg to wind line out from l0 to l1 m (l1 < l0): integral of dl / r_pack."""
        n_ = 200
        ls = [l0 + (l1 - l0) * (k_ + 0.5) / n_ for k_ in range(n_)]
        return sum(abs(l1 - l0) * 1000.0 / n_ / _rpk(x) for x in ls) * 180.0 / math.pi

    class _Winch:
        """D52 mechanism state for the timeline: wiper w, sleeve s (w - s in 0..play), clutch c (1 in, 0 out), the drum's
        own angle d (deg from its wiper-0 pose, winch.kin winch_deg), line out (m). The collar sits at rotor_ratio x w -
        (1 - c) x clutch_deg x rotor_ratio (it lags the shaft by what screws it along)."""

        def __init__(self, w=0.0):
            self.w, self.s, self.c, self.d, self.lo = w, w, 1.0, 0.0, 0.0

        def coll(self):
            return _RT * self.w - (1.0 - self.c) * _CLD * _RT

        def fwd(self, dw):
            play = min(dw, _PLAY - (self.w - self.s))
            self.s += dw - play
            self.w += dw
            self.c = max(0.0, self.c - dw / _CLD)

        def back(self, dw):
            if self.c < 1.0:                                   # the collar comes in: the drum's gaps meet its dogs
                p_ = 60.0
                co = self.coll()
                self.d = co + p_ * round((self.d - co) / p_)
            ci = min(dw, (1.0 - self.c) * _CLD)
            self.c = min(1.0, self.c + ci / _CLD)
            self.w -= dw
            self.s = min(self.s, self.w)
            self.d -= _RT * (dw - ci)                          # the drum winds with the shaft once the collar is in

        def st(self, **kw):
            return dict(wiper_deg=round(self.w, 4), sleeve_deg=round(self.s, 4), clutch=round(self.c, 4),
                        winch_deg=round(self.d, 3), **kw)

    def _lpd(lo):
        return _RT * 2.0 * math.pi * _rpk(lo) / 360.0          # line per backward wiper deg (mm)

    def _interleaved_cock(M, pre=""):
        """D51j / D52: the cock as forward steps (the collar screws out, the play, step_deg of sleeve), each followed by a
        backward wind of its slack (the collar screws in, then the drum winds). Four phases per step."""
        out, c, k = [], 0.0, 0
        n_ = int(math.ceil(_CS / _CK["step_deg"] - 1e-9))
        lo0 = M.lo
        tf_, tb_ = _CK["t_fwd_s"], _CK["t_back_s"]
        while c < _CS - 1e-6:
            k += 1
            c1 = min(c + _CK["step_deg"], _CS)
            dx = (c1 - c) * _CK["mm_per_deg"]
            M.fwd(_CLD)
            out.append((pre + "unclutch", 0.25 * tf_,
                        f"Cock step {k} of {n_}: motor FORWARD; the finger holds the winch collar, so the screw draws it out "
                        f"of the drum's dogs in {_CLD:.0f} deg (the sleeve stands: the hex ring's play).",
                        M.st(dir=1.0)))
            M.fwd(_PLAY - (M.w - M.s) + (c1 - c))
            last = c1 >= _CS - 1e-6
            out.append((pre + "cock", 0.75 * tf_,
                        f"Cock step {k} of {n_}: the play ends at {_PLAY:g} deg, then sprag #1 drives the big gear "
                        f"{c1 - c:.0f} deg and the carriage draws {dx:.0f} mm; that much line goes slack between the drum "
                        f"and the yoke (the drum stands)" + (": the cock stop, short of the release." if last else "."),
                        M.st(cock=_CF * c1 / _CS, slack_mm=dx, dir=1.0)))
            M.lo = lo0 - c1 * _CK["mm_per_deg"] / 1000.0
            wb = _CK["wind_margin_deg"] + dx / _lpd(M.lo)
            M.back(_CLD)
            out.append((pre + "clutch_in", 0.3 * tb_,
                        f"Take-up {k} of {n_}: motor BACKWARD, the backstop holds the cock, sprag #1 freewheels; the collar "
                        f"screws into the drum's dogs in {_CLD:.0f} deg (the drum stands).",
                        M.st(dir=-1.0)))
            M.back(wb)
            out.append((pre + "take_up", 0.7 * tb_,
                        f"Take-up {k} of {n_}: the drum winds the {dx:.0f} mm back ({wb:.0f} deg; stops early at "
                        f"{D51['tension']['takeup_n']:g} N)" + (": COCKED (READY), the line straight." if last else "."),
                        M.st(slack_mm=0.0, line_out_m=round(M.lo, 4), dir=-1.0)))
            c = c1
        return out

    _M = _Winch(0.0)
    _COCK1 = _interleaved_cock(_M)
    _f_stop = (_FS - _CS) / (_REL - _CS)                 # fire-branch progress at the fire stop (0.8 = full draw)
    _ck_stop = _CF * (1.0 - _f_stop / 2.0)
    _slack_f = (_FULL - _CS) * _CK["mm_per_deg"]
    _FIREP = []
    _M.fwd(_CLD)
    _FIREP.append(("fire_arm", 0.12, "FIRE, stage 1: motor FORWARD: the collar screws out of the drum's dogs (the sleeve "
                                     "stands: the play).", _M.st(dir=1.0)))
    _M.fwd(_PLAY - (_M.w - _M.s) + (_FS - _CS))
    _FIREP.append(("fire_draw", 0.4, f"FIRE, stage 1: the big gear draws the carriage from the cock stop ({_CS:g}) to full "
                                     f"draw ({_FULL:g}) and on to the plateau middle ({_FS:g}; the release is at {_REL:g}): "
                                     f"{_slack_f:.0f} mm of line goes slack.",
                   _M.st(cock=_ck_stop, slack_mm=_slack_f, dir=1.0)))
    _M.lo = _M.lo - _slack_f / 1000.0
    _wb = _CK["wind_margin_deg"] + _slack_f / _lpd(_M.lo)
    _M.back(_CLD)
    _FIREP.append(("fire_clutch", 0.2, f"FIRE, stage 2: motor BACKWARD at full draw (the backstop holds it): the collar "
                                       f"screws into the drum's dogs.", _M.st(dir=-1.0)))
    _M.back(_wb)
    _FIREP.append(("fire_take_up", 0.5, f"FIRE, stage 2: the drum winds the {_slack_f:.0f} mm ({_wb:.0f} deg, to "
                                        f"{D51['tension']['takeup_n']:g} N): the line is taut through the pusher hole.",
                   _M.st(slack_mm=0.0, line_out_m=round(_M.lo, 4), dir=-1.0)))
    _M.fwd(_CLD)
    _FIREP.append(("fire_unclutch", 0.12, f"FIRE, stage 3: motor FORWARD: the collar screws out in {_CLD:.0f} deg (the "
                                          f"sleeve stands: the play); the rubbing finger holds the free drum, the line stays taut.",
                   _M.st(dir=1.0)))
    _M.d += _wind_deg(0.0, _M.lo)                        # the drum pays out with the dart (taut: no snatch)
    _M.lo = 0.0
    _M.fwd(_PLAY - (_M.w - _M.s) + (_REST - _FS))
    _FIREP.append(("fire", 0.6, f"The play ends, the big gear turns on: the relieved tooth lets go at {_REL:g}: the carriage "
                                "throws the dart and the free drum spins up with it on the taut line; the big gear runs on "
                                "to rest.", _M.st(cock=0.0, line_out_m=0.0, dart_flight=0.05, dir=1.0)))
    _M.d += _wind_deg(4.6, 0.0) % 360.0                 # (the CAD timeline turns the drum by the payout mod 360: the
    _M.lo = 4.6                                          # drum is round except its dogs, which are clear of the collar)
    _FLIGHT = ("flight", 1.5, "Dart in flight; the free drum pays out (the finger rubbing on its rim, about 0.5 N of line drag).",
               dict(dart_flight=1.0, line_out_m=4.6, fired=1, winch_deg=round(_M.d, 3), dir=0.0))
    _TB = []
    for (nm_, tt_, lo1, txt, extra) in (
            ("tow", 6.0, 1.6, "Motor BACKWARD: the drum winds: the rover winches toward the anchored dart; the worm holds "
                              "the load when stopped.", {}),
            ("reel_in", 3.0, 0.4, "Motor BACKWARD: the dart is reeled in until about 0.4 m remain.", dict(dart_return=0.6)),
            ("approach", 4.0, 0.0, "Motor BACKWARD, slow: the line pulls the dart over the sled's nose into the cradle and "
                                   "tail first into the carriage until SW_SEATED.", dict(dart_return=1.0))):
        if _M.c < 1.0:
            _M.back(_CLD)
            _TB.append(("tow_clutch", 0.2, "Motor BACKWARD: the collar screws into the drum's dogs (their chamfered tips "
                                           "find the gaps; the rubbing finger holds the drum).", _M.st(dir=-1.0)))
        dd_ = _wind_deg(_M.lo, lo1)
        _M.back(dd_ / _RT)
        _M.lo = lo1
        _TB.append((nm_, tt_, txt, _M.st(line_out_m=lo1, dir=-1.0, **extra)))
    _WF = _M.w
    # S keys (D51, D52): wiper_deg (main shaft, coupler, bus gear), sleeve_deg (wiper - the hex ring play, 0..36),
    # cock (0..1; in the fire_* phases the fire-branch progress, launch.kin), fired, clutch (winch collar: 1 in the dogs,
    # 0 out), winch_deg (the winch drum's own angle; not drum_deg, the old selector drum key), line_out_m, dart_flight, dart_return, anchored, aim_deg (fixed 34),
    # slack_mm (line slack between the drum and the yoke during a cock step; launch.line_path hangs it).
    TIMELINE = [
        ("load", 2.0, "Dart seated on the carriage (SW_SEATED), carriage home (SW_HOME), rail fixed at 34 deg, line taut, "
                      "the winch collar in the drum's dogs.",
         dict(wiper_deg=0.0, sleeve_deg=0.0, cock=0.0, fired=0, clutch=1.0, winch_deg=0.0, line_out_m=0.0, dart_flight=0.0,
              dart_return=0.0, anchored=0, aim_deg=D51["pitch_deg"], dir=1.0, slack_mm=0.0)),
    ] + _COCK1 + _FIREP + [_FLIGHT,
                           ("anchor", 4.0, "The dart plants its foot and screws its two drills into the ground.",
                            dict(anchored=1)),
                           _TB[0], _TB[1],
                           ("release", 2.0, "The base stops (the worm holds the line), then the dart unscrews its drills "
                                            "and lets go.", dict(anchored=0, dir=0.0)),
                           _TB[2], _TB[3]] + _interleaved_cock(_M, "re_")

