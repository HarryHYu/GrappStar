"""The whole D51 build order (state D55) in plain words: one list for the guide, the step pages and the sim. Not a module of
its own: winch.steps() returns it. Stage numbers follow params ASSEMBLY_STAGES. Every screw is M3 x 8.

tools/build_order.py plays the moves of this list backwards and checks that nothing is in the way and that a driver reaches every
screw. The separate test stages (base/stages/*, tools/stages.py) use the same names for the parts.
"""
from __future__ import annotations


def build_steps(P, play=36.0, clutch=29.3, ratio=1.5):
    import launch_line as LN
    from cad.parts import hardware as HW
    t = HW.totals(P)
    deck = ["frame_deck_1", "frame_deck_2"]
    pull = [f"launch_spring_{sd}_{i}" for sd in "lrm" for i in range(5)]
    hooks = [f"launch_spring_{sd}_hook_{e}" for sd in "lrm" for e in "ac"]
    return [
        dict(stage=100, title="Print and sort the parts",
             text="Print every part lying as it does in its 3MF file. PLA for the big frame parts, PPA-CF (dry, hardened nozzle, 100 "
                  "percent) for gears, shafts, sled, yoke, drum and collar, TPU for the two bumpers and the two rubbing fingers. "
                  f"There is one screw size, M3 x 8 ({t['screws']} of them), and one insert size ({t['inserts'] - HW.COUPON_INSERTS} in the machine). The rest holds by "
                  "itself: square lugs, bridges and pegs. The only filament pins are the two in the small gear: they are the fuse. There is nothing to glue.",
             parts=[]),
        dict(stage=101, title="Press in the brass inserts",
             text="Only where this list says so: 6 in the deck, 2 in the rear end of the rear rail, 4 in the left flanks of the two rails, 4 in the underside of "
                  "the yoke, 3 in the motor cover. Soldering iron with the insert tip, about 220 C in PLA and 280 C in PPA-CF. Rest the insert on its hole (4 "
                  "mm), let it sink by its own weight and a light push until it is level or just below. Every smaller hole (2.6 mm) "
                  "takes the screw straight in the plastic: turn it in slowly, stop when the head touches, never tighten hard.",
             parts=[]),
        dict(stage=102, title="Deck",
             text="Slide the two deck tiles together from above. For the bench: screw them to a board with wood screws through the larger "
                  "holes, the four round the two bridges first (they take the kick of the shot). On the rover: lay the deck down with "
                  "its launch side forward, mark the same holes, drill 3.4 mm, and use any M3 bolts that reach through, with a washer and a "
                  "lock nut under the plate.", parts=deck),
        dict(stage=110, title="One-way bearings into their gears",
             text="A small loose key joins each bearing to its gear: a wide nose on one side, a narrow one on the other. The side that just fits the slot on "
                  "the bearing's outside is the right one. Key into the gear's pocket from inside, then the bearing over it, slot over the nose. Each bearing grips in one direction only, so test it before you go on. Look at the open side with "
                  "the bearing and hold the gear still. DRIVE GEAR: the inner ring must grip when you turn it clockwise and slip when you "
                  "turn it back. BIG GEAR (its bearing also faces you): the inner ring must slip clockwise and grip counter-clockwise. "
                  "Wrong way round? Drive gear: push it out from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. Then the other way up.",
             parts=["launch_big_gear", "launch_backstop", "launch_drive_gear", "launch_sprag", "launch_key_backstop", "launch_key_sprag"]),
        dict(stage=111, title="Rail pieces onto the right side plate",
             text="Right side plate, inner face up. Lay the rear rail on it, then the front rail: the square lugs drop into the square "
                  "holes. Turn it over and put in 4 x M3 x 8 from outside.",
             parts=["launch_side_r", "launch_rail_rear", "launch_rail_front"]),
        dict(stage=112, title="Big gear and its axle",
             text="Hold the big gear in the slot under the rail, its bearing towards the right side plate, and push the gear axle in from "
                  "outside: the square goes into the plate, the rib on the axle into the slot in the bearing. 2 x M3 x 8 through its "
                  "round flange into the plate: never leave them out, this axle carries the brake. Check: seen from the left, the gear turns clockwise only.",
             parts=["launch_gear_stub"]),
        dict(stage=113, title="Drive gear and launch sleeve",
             text="Hold the drive gear in the slot next to it, its bearing towards the right plate, and push the launch sleeve in from "
                  "outside until its cup is close to the plate, its rib in the slot of the bearing. Turn the big gear so that its long "
                  "gap without teeth looks up into the track.",
             parts=["launch_sleeve"]),
        dict(stage=114, title="Loose rings and the left side plate",
             text="Slide one loose ring onto the axle and the one with the nose onto the sleeve, nose first. Then the left side plate "
                  "over both ends: 4 x M3 x 8 into the brass inserts in the rails. Spin the sleeve by hand: it must turn freely; a tight spot means a screw pulled something crooked, so "
                  "loosen all eight and tighten them again evenly.",
             parts=["launch_spacer_big", "launch_spacer_drive", "launch_side_l"]),
        dict(stage=115, title="Contacts on the rail",
             text="The two green levers are the same print: one on the left wall (felt by the dart), one on the right wall (felt by the "
                  "carriage). For each one: one screw into the step on the wall, with a bare wire end under its head, screwed right down; one "
                  "screw down through the end of the lever, also with a bare wire under its head, screwed right down too; then the lever "
                  "onto its square lug with one screw at its root. The two screws then stand a little less than 1 mm apart, touch when the "
                  "lever is pressed, and part again by themselves. Nothing to adjust.",
             parts=["launch_sw_home", "launch_sw_seated"]),
        dict(stage=116, title="Carriage",
             text="Set the yoke on the sled, tongue into the slot, 4 x M3 x 8 from below. Slide it into the track from the REAR end of "
                  "the rail, round nose first, teeth down, all the way to the front. It must fall from end to end by its own weight when "
                  "you tilt the rail. Then the two soft bumpers onto the square pegs of the stop ears, 1 x M3 x 8 each from outside: they stop the "
                  "carriage and press it back 3 mm, that is on purpose. A small "
                  "click from the right lever tells that the carriage is home.",
             parts=["launch_carriage", "launch_carriage_yoke", "launch_bumper_l", "launch_bumper_r"]),
        dict(stage=117, title="Launcher onto the deck",
             text="Lift the nose of the launcher a finger's width, slide both feet back under the two bridges on the deck until they stop, then "
                  "lower the nose: the front edges drop behind the two low steps. One M3 x 8 at the front of each foot. No springs yet. With "
                  "the hand crank on the six sided end on the left: turning it counter-clockwise (FORWARD) pulls the carriage back, "
                  "one tooth after the other, and at the very end lets it go; turning it back does nothing.",
             parts=[]),
        dict(stage=130, title="Line into the drum",
             text="Push the end of the line from the groove through the small hole into the drum's bore, tie a thick knot (figure of "
                  "eight, twice) and pull it back into its pocket. Nothing may stick into the bore. The two soft rubbing fingers onto the "
                  "front wall of the frame, 1 x M3 x 8 through each foot.",
             parts=["winch_frame", "winch_drum", "winch_finger_drum", "winch_finger_collar", "winch_line_pack"]),
        dict(stage=131, title="Drum, collar and shaft",
             text="Hold the drum in the wide space of the frame, its teeth towards the narrow side, and the collar beside it, teeth to "
                  "teeth. Push the shaft in from the wide side, six sided end first: through the drum, then turn it so that the collar "
                  "climbs onto the coarse thread, then through both walls. Round bearing plate over the thick end, its peg into the "
                  "wall, 1 x M3 x 8. Winch gear onto the six sided end, 1 x M3 x 8 from the side through its hub.",
             parts=["winch_collar", "winch_shaft", "winch_bushing", "winch_gear"]),
        dict(stage=132, title="Try the winch by hand",
             text=f"Hold it so that the winch gear is on your left. Turn the gear: one way the collar walks into the drum's teeth and winds "
                  f"it, the other way it walks out again and the drum stands still, free to spin. It takes about {clutch * ratio:.0f} degrees of the "
                  "gear, about a seventh of a turn, each way.",
             parts=[]),
        dict(stage=133, title="Winch onto the rail's rear end",
             text="Put the two loose square blocks into the rail's rear end, push the winch frame over them from behind and put in 2 x "
                  "M3 x 8 from behind, one near each edge. The blocks carry the load, the screws only hold it together. Look along the rail: the "
                  "line leaves the TOP of the drum and points straight at the hole in the yoke.",
             parts=["launch_winch_key_l", "launch_winch_key_r"]),
        dict(stage=134, title="Gear stand and its three gears",
             text="Gear stand into its place between the low ridges on the deck, 2 x M3 x 8. The three equal gears onto the three posts from the "
                  "motor side, then the long bar over the ends of the posts and round the hub of the winch gear, 2 x M3 x 8 into the first and the last post. The bar sets the distance of the gears: put it on before you tighten the stand. If it does not go on by itself, loosen the 4 screws of the rear rail as well, put it on, tighten the rail, then the stand. The gears must turn freely "
                  "and mesh with the winch gear.",
             parts=["winch_bracket", "winch_idler_1", "winch_idler_2", "winch_idler_3", "winch_idler_bar"]),
        dict(stage=140, title="Drive disc and new cover on the wiper motor",
             text="Battery unplugged. Exactly as in test stage 2: drive disc on the white wheel (the wheel's off-centre pin in the slot, "
                  "4 x M3 x 8 into 2.5 mm holes), grease, the loose ring on it, the shaft on the ring, then the new cover on the gearbox's own screws.",
             parts=["motor_gearbox", "motor_wheel_pin", "motor_white_wheel", "motor_disc", "motor_disc_screws", "motor_puck", "motor_shaft", "motor_cover"]),
        dict(stage=141, title="Motor plate, small gear, main gear",
             text="Motor cover against the back of the motor plate, 3 x M3 x 8. Small gear onto the shaft, two bits of filament, 40 mm long, straight through gear "
                  "and shaft, one end melted to a head: they are the fuse and break before anything else does. Main gear onto the plate's round stub (a little "
                  "grease), then the main shaft into its six sided hole.",
             parts=["motor_plate", "motor_pinion", "motor_shear_pins", "drum_coupler", "drum_shaft"]),
        dict(stage=142, title="Motor unit into the machine",
             text="Stand it on the deck on the right of the launcher and slide it to the left between the two ridges: the main shaft goes into the "
                  "cup of the launch sleeve, the main gear's second ring of teeth between the teeth of the first of the three gears. If it stops, turn "
                  f"the three gears a little; do not push hard. 2 x M3 x 8 through the foot. The cup has {play:g} degrees of play on the shaft: "
                  "that is on purpose, it gives the winch time to let go of the drum before the carriage moves.",
             parts=[]),
        dict(stage=143, title="Third contact",
             text="The third green lever feels the six bumps on the main gear. Put its two contact screws and wires in first, as on the rail. Push it in "
                  "from the front, low over the place of the Jetson, then up under the main gear and onto its square lug, 1 x M3 x 8 at its root from the "
                  "motor side.",
             parts=["winch_sw_index"]),
        dict(stage=150, title="Line to the dart",
             text="Wind the line onto the drum with the motor in slow BACKWARD, holding it lightly tight with a glove, the turns side by "
                  "side. Leave 1 m out. Lead the end forward through the hole in the yoke and tie it to the dart (its own sheet shows the "
                  "knot). Dart into the half pipe from the front, tail against the yoke, folded pods over the edges: the left green lever "
                  "closes. Never shoot without the line, and never shoot with nothing in the half pipe.",
             parts=["launch_line_p"] + [f"launch_line_a{k}" for k in range(LN.N_A)] + ["launch_dart"]),
        dict(stage=160, title="Electronics box and wires",
             text="Battery unplugged. Fill the box on the table: computer board (ESP32-S3) in its place, the small bar over it (one end in the slot, 1 x "
                  "M3 x 8 at the other); motor driver (BTS7960) on its two pins, 2 x M3 x 8 in the other two corners; the small hole board with the "
                  "resistors down into its two grooves; the fuse with a cable tie. Put the box on the deck from the LEFT, about 1 cm behind its place, and push it "
                  "forward: its two tongues go under the bridges. 1 x M3 x 8 through the tab on its left. Contacts: one wire of each to its pin "
                  "(carriage home 21, dart seated 41, main gear bumps 40), the other to GND. Motor: two wires to M+ and M-; if FORWARD turns "
                  "the main gear the wrong way, swap these two. The wiper's third wire (park switch) stays unused. Slide the lid in from the "
                  "left, 1 x M3 x 8.",
             parts=["frame_ebay", "frame_ebay_lid", "frame_ebay_esp_clamp", "frame_pcb_esp32", "frame_pcb_bts7960", "frame_perfboard", "frame_fuse_20a"]),
        dict(stage=161, title="Jetson",
             text="Set it into its rim on the front of the deck, plugs to the front, a cable tie or strap through the two slots and over it. USB "
                  "to the box, camera and video into the Jetson, its power lead from the battery.",
             parts=["base_jetson"]),
        dict(stage=999, title="Springs (only at the test that needs them)",
             text="Carriage home, motor unplugged, safety glasses on. Loop of a spring into the slot of the front gate, red pin through from "
                  "outside until its thumb plate touches, 1 x M3 x 8 from above into the pin. A loop of the 1 mm line through the spring, pin to pin: if the steel breaks, the line catches it. Pull "
                  "the other loop back to the yoke with pliers or a loop of line (about 1 kg) and pin it the same way. Start with ONE, on the right; the "
                  "second goes on the left; a third goes outside the right one on the same two pins, one pin through both loops. The test sheet says when to "
                  "add the next. The red safety bar goes from the left into the window just in front of the drawn yoke (the rear one when the front edge of the yoke is "
                  "between the two lines on the rail), never into one behind it. It stops the carriage, not the dart. Nobody in front, ever.",
             parts=["launch_pin_gate_l", "launch_pin_gate_r", "launch_pin_yoke_l", "launch_pin_yoke_r"] + hooks + pull),
    ]
