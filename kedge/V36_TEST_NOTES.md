# KEDGE v36: Harry's PLA fit test, findings to fix

Started 20 Dec 2026, from the PLA fit-test plate T (frame, back plate, board trays, leg motor holder, caps, covers, lid, nose).
Harry's rule for this round: do NOT change v36 yet. Print and test the rest (plate U: drill arms, drills, axle pins, righting leg,
leg pins and plugs, reprints of the holder and lid), collect every finding here, then fix them all at once in the next version.

His overall point: v36 does exactly what the design set out to do, but the design itself needs fixing. Real prints are never
perfect, so the design needs more tolerance, simpler parts, and parts that are easy to take apart and repair.

## Findings (Harry's words in quotes, then what it means)

1. Leg motor holder (the small box that pushes up into the front from underneath).
   "how tf is this stable enough there's so much empty space around it", "the motor holder is just literally about to fall off".
   It sits loose in its well with a lot of empty space round it, and only the belly cover holds it in.
   Its inside also printed badly ("the inside is just cooked"), because it printed standing on its curved bottom. The print
   orientation is already fixed in the pack (19 Dec: it lies on its flat side), but the holder itself needs a redesign:
   a snug, positive location and its own hold in the front block, using the empty space there.
    -> v37: the front block is filled solid round a snug well (0.3 a side, chamfered lead-in 0.8). The holder has one M3 x 8 screw up through its front foot into an insert in the front block, so it cannot drop out even with the belly cover off. Walls 1.2 (v36 front wall 1.0, floor 0.6 under the can gone). Prints upright on its flat bottom, nothing to support inside.
2. Board trays (the ribbed bottom one and the flat top one). "rather unstable especially the bottom one that clicks".
   They need firm location that still works with imperfect prints (more clearance plus a positive stop or clamp, not a
   snap that depends on exact sizes).
    -> v37: no click any more. Deck 2 rides on ledges with lips over it (0.3 a side) and jams in a wedge seat at the front (the slot narrows from 1.6 to 1.1 over 6 mm, so it holds whatever its printed thickness). Deck 1 runs under lips on the rails with its front tongue in the bulkhead slot. Both decks' tail tongues sit in pockets in the tail cover, so the cover keeps them in. Cells: a printed TPU clamp beside each cell presses it into its saddle with about 7 N (the v36 ribs about 0.2 N).
3. The frame (the biggest part) is meant to be PPA-CF. "with pla we already can't ensure quality so with ppacf it'll only
   be worse". Simplify the PPA-CF parts: fewer small features, bigger tolerances, and only put in PPA-CF what needs it.
    -> v37: the frame lost the tail T-slots, the JST bracket and lip, the deck grooves; the leg plugs are plain discs; every PPA-CF part has a flat face on the bed (orientation table in the pack). The frame stays one part: it carries every load.
4. Fits and joints in general. "our intricate parts are barely fitting so u may need to redesign the joints and stuff a bit
   more tolerance". More clearance on every slide, slot and tongue.
    -> v37: one fit table in the generator (slide 0.30 a side, run 0.40, key 0.20, pocket 0.30, snap 0.45, ...); every joint takes its clearance from it. A fit coupon (plate 0, PLA, about 1 h) tries each fit at three sizes before the big parts are printed: step 0 of the run sheet.
5. Taking it apart. "these joints should be much easier to take apart", "shit will break and the last thing we want is not
   even being able to get in". Every joint must come apart easily for repairs.
    -> v37: no glue. Tail cover 2 screws, holder 1, caps 1 each (5 screws, all M3 x 8, all from outside); decks slide out, cell clamps lift out, lid slides back, nose pulls off, leg plugs pull out with an M3 screw in their 2.5 mm hole; the pins drive by their flats and are kept in by the caps and plugs.
    -> v37 round 3 (review): the leg plugs could not come out (solid 0.05 presses, their puller hole was where the plug has no material), so the leg, its couplers and its motor were trapped and the folded leg's pad blocked the top cover. Now the plugs are TPU with a centre hole and the leg couplers slide on their stubs: an M3 x 8 through the plug into the coupler's pull hole pulls both out; then the leg turns free by hand (lift it and slide the top cover off), or with the belly cover off the holder and leg motor drop out (a slot in each leg cheek lets the stubs out) and the leg lifts off. Powered, key 2 raises the leg and the top cover slides off. Every path checked on the CAD; run sheet section 5 lists them.
    -> v37 round 4 (review): the take-apart order is now one list for everyone: line, tail cover (it locks the covers), belly cover, leg couplers (stop turning the M3 when it bottoms, then pull), lift the leg by hand, top cover off under it, leg down, holder screw: the holder and motor drop out, leg off. The leg couplers sit SNUG on the stubs now (no backlash; fit coupon row J picks how snug) and still pull off.
    -> v37 round 4b: the leg's joints now carry the righting load with margin: the leg couplers have six flats round them (not one), sitting snug in six-flat holes in the leg's cheeks, and the leg is printed in PPA-CF. Checked with a finite-element model of the cheek: the single flat bent the cheek's ring and would have cracked it at the hardest righting push; six flats share the load and the stress is a quarter. The weakest link left is the coupler's grip on the motor's own thin steel shaft: at a hard landing that small printed coupler gives first (reprint it, 0.1 g), never the motor.
6. Back plate and the rope. "this is taking literally all the force like i don't like how it's just a cap... the rope should
   be more attached to the body". It is also hard to get in. The line should tie to the frame itself; the back plate should
   become an easy cover. (The other option, making it truly one with the body and strong, he accepts only if it really
   fits and is strong; it does not now.)
    -> v37: the line now ties round a 6.5 x 4.5 bar that is part of the frame (across the tail bay, between the rails). The back plate is a plain 4 mm cover with two line holes and 2 screws; it carries no tow. Bar at 75 N: 13 MPa (safety factor 6). The line's exit moved (V37_LAUNCH_INTERFACE.md).
    -> v37 round 3 (review): threading the line round that bar with deck 1 and the capacitor in was not doable. First fix: a steel M3 x 30 line screw across the tail bay. Harry, 21 Dec: no buying, and "why do we need a screw for the rope... printing ppacf is much stronger", "design it elegantly, tapered, smooth". Final: the line ties round a Ø4 bar printed in a tie block on the frame's centre line at the tail, threaded from OUTSIDE at any time through a window in the tail cover (a paperclip leads it round the bar's front), bowline behind the tail face inside the launcher pusher's hole. The block runs flush into the bay floor's faces with r 3 fillets, the floor into the rails and keel; the mouth is rounded r 1.5, the bar's roots r 0.4 (75 N: the bar 6.1 MPa at its fillets, in the layers, SF 13; the block's root 4.5 MPa across the layers, SF 4.4 on 20). The tail cover carries no tow and never touches the line.
    -> v37 round 4 (review): the bar still could not be threaded (the line had to go 1.4 mm over it under the deck). Now the line runs round a Ø5.8 POST printed in the frame's tie block through a U-shaped tunnel (bore 3.0) whose two mouths you see through the tail cover's window: a small printed curved threader (on the fit coupon, or a paperclip bent round the coupon's former) is turned through it like a curved needle, the line taped to its tail. Checked on the meshes over the whole turn: it touches nothing (0.2 mm clearance at the tightest). No tension, no tools but tweezers. The first time a sandpaper strip pulled through the same way polishes where the line bears. 75 N: the post 7.9 MPa at its roots across the layers (SF 2.5), 4.3 MPa shear (SF 3.5). No screw, no glue; the line never touches the cover.
    -> v37 round 4b: threading made easy: the first time with the tail cover off, a paperclip bent round the coupon's post into a half ring, the line taped along its outside, pushed in one hole and out of the other with a finger on each; both ends out through the cover's window, cover on, then tie. The tunnel's top is now pointed (prints without sagging). The post's strength is quoted as a range, with a luggage scale pull test before the first launch (40 N on a PLA test frame, 150 N on PPA-CF).
7. Nose. "how does the nose even stay there like yeah it fits but how is it joined". Nothing holds it: it sits on a cone with
   0.12 mm clearance and no lock. It needs a real hold that can still be undone.
    -> v37: a bead inside the TPU nose snaps into a 0.45 deep groove round the frame's nose seat; it comes off with a firm pull. Coupon row F tests the snap on his printer first (three groove sizes).
    -> v37 round 3: the nose sat 0.37 to 0.45 loose on its seat cone; now 0.12. The bead is a 45 deg V fused into the wall (it prints tip down without a ledge), and the nose is solid TPU above the camera up to the leg's flute (no flute walls hanging over the hollow).
8. Use the empty space. "there's a lot of empty space that could be used", mainly at the front. Make parts more solid where it
   helps, while keeping weight down and the balance right. (Infill can differ per part, and Bambu Studio can make chosen areas
   denser with modifiers, so local solid areas are possible.)
    -> v37: filled: the lower front block, the space between the leg's knuckle and the deploy cradle up to the lid, a chin block in the nose seat. Everything at 100 % infill: 252.5 g, centre of mass folded x 82.6 (v36 83.5), z 1.0. Also found: the leg's flute cut the nose seat open at the top, so the inside of the nose was open to dirt (v36 too); the seat is solid under the flute now.
9. Leave room for the wiring.
    -> v37: wire room rechecked with all 48 wires. Found and fixed: in v36 both worm motor leads ran down beside the belly cover's hooks, which would pinch them as the cover slides on. v37 has a passage up behind the holder and across into a channel above the hooks. Deck 2 has wire windows; drill leads get a 40 mm service loop.
10. Small parts snap. "some parts in this design are just too small as well man and they snap when removing supports" (the
    lid's tabs snapped). Nothing tiny that gets handled; design to print with few or no supports.
    -> v37: no handled tab under 2 mm (the lid's front tongues are 2.05 x 1.6 and the lid prints flat with no supports); a wall check per part (1.2 general) and a sharp-edge check were added to the pipeline; in round 2 the outer edges the check finds get a 0.6 chamfer in the print files. The drill arms now print on the head's flat face (v36 stood them on the round shoulder with the head on supports) and the leg motor holder on a flat bottom.
11. Reduce the complexity of the parts printed in PPA-CF in general.
    -> v37: as 3, and the v36 thin spots are fixed: keel 1.2 (was 1.0), holder front wall 1.2 (was 1.0), leg plug a plain D disc 1.2 thick at its thinnest (no feather edge).

## Changed now anyway (Harry asked for it straight away, 20 Dec 2026)

12. Drill tips: "why tf is it that round and why does the screw's thread start so high up... make it sharp mate like our main problem
    is entering the dirt in the first place. once we can get the tip in slightly the drill will pull us in". Done: sharp Ø0.6 point and
    the thread runs down the point to 1.2 mm from the tip (only the drill augers changed). Details in V36_PROGRESS.md (20 Dec).
    -> v37: kept: the same sharp augers.

## Still to test (plate U)

Drill arms on their axle pins, the pods swinging and stopping, the caps on the side lobes, the righting leg and its pins and
plugs, the reprinted holder and lid. Add the findings below.

## Findings from plate U (20 Dec 2026)

13. Harry: "not much to change ig.... as long as motors are held fine in place". Check of each motor:
    - Drill motors: held. The can's flat sides key it in the arm's tube (it cannot spin), its back end sits at the arm's end wall
      (1.2 mm room for the terminals, so it can move back up to 1.2 mm), and the drill screwed onto its shaft holds the front.
    - Front (deploy) motor: sits in its pocket with the gearbox on the pocket walls; only the small lid holds it down, and the lid's
      tabs are what snapped. Not good enough.
    - Leg motor: in the loose holder (finding 1). Not good enough.
    -> v37: drill motors: a 2 mm post on the arm's end wall takes out the 1.2 mm play (the terminals stay free beside it). Front motor: a screwed part does not fit (no frame within reach for an insert, the leg and rails are in the way); it is held by its shaft pressed into both couplers, the lid's hump now 0.05 over the gearbox, and the lid has two 2 mm tongues printed flat. Leg motor: see 1. Found: nothing positively held a drill unit against being pulled outward along its axis (the can only sat in the tube by friction), so once the point bites and the screw pulls, the auger and motor could walk off the arm. Fixed in v37 round 2 with a LOCK WIRE: a straightened paperclip pushed in through a small hole near the auger's base runs round a channel between a groove in the arm's tube and a groove inside the auger. The auger still spins freely, the pull goes from the auger straight into the arm (not through the motor's gearbox), it holds about 500 N (design 100 N; the screw itself can pull about 34 N), and it comes out with pliers.
    -> v37 round 3 (review): the auger was driven only by its self-cut thread on the motor shaft and one loose nut, so it jammed itself tight on the shoulder or the lock wire. Now ONE M3 nut on the shaft drives a hex pocket with 1.2 mm of float each way, a brass insert screwed on cold against it is its jam nut (on the side drilling pushes the nut into), the shaft runs in a 3.1 clearance bore: torque only through the nut, push on the arm's shoulder, pull on the lock wire, the gearbox carries no thrust (the motor sits 0.4 off its post). Nothing to buy (2 nuts, 2 of the 40 inserts). A printed nut gauge sets the nut and lets you try the nut and an insert in the auger's pocket sizes. The lock wire goes in through ONE hole, made per hand so drilling drags it further in, its tail bends into a slot under the auger's outside; standard paperclips only (0.9 to 1.0). The drill leads now leave the rails at z 14 to 15.4 (x 60.6 to 63.2), out of the arm's sweep, 1.7 to 2.6 from the auger hub (at z 12 they were 0.5 to 0.8 from the arm and the hub, pinched); in the arm they go up a hole that no longer cuts into the coupler's D bore.
    -> v37 round 4 (review): the right drill's jam insert now sits 2.5 to 7.5 mm off the gearbox face (it was 1.4, too close to where the shaft's thread may stop), with its own nut gauge (R) and a printed insert wrench on the coupon. The drill leads leave the rail through a narrow upright slot that grips them: their length outside is set once (a pen mark 20 mm from the solder joint) and checked over the pod's whole swing at that fixed length (0.44 mm clear); the inside loop is laid before the covers go on, nothing is pushed in blind. The motors sit 0.15 off their posts again and the gearbox's corners bear on a flat ring in the auger, not on its 45 deg roof.

## Plan for the next version (v37), everything above plus my own additions

Holding things firmly
- Leg motor holder: snug pocket, one M3 screw into a brass insert so it cannot drop out, the empty space round it filled, a flat
  face to print on. (1)
- Front motor: held down by a part that screws on, not by the small tabbed lid. (13, 10)
- Board trays: more clearance, then held firmly (stop at the front, back cover or one screw at the back); no click that depends on
  exact sizes. Batteries clamped so they cannot rattle (the ribbed tray only pressed them with about 0.2 N). (2)
- Nose: a real hold that can be undone: a ridge on the frame that the rubbery TPU nose snaps over; one screw if that is not enough. (7)
- Drill motors: keep as they are; take out the 1.2 mm play at the back. (13)
The line
- Tie the line to the frame itself (a thick bar across the frame's tail end); the back plate becomes a plain cover that comes off
  easily, with a hole for the line. Base must follow if the line's exit point moves. (6)
Taking it apart
- No glue anywhere: pins drive by their flat sides and are kept in by caps and plugs that come off. (5)
- Few screws, all the same (M3 x 8 into brass inserts), all reachable from outside. (5)
- Drill motor wires: small plugs at the pods if Harry has them (pods come off without desoldering); otherwise a service loop.
Printing
- More clearance on every fit, all set from one place in the generator so every fit can be loosened or tightened at once. (4)
- A small fit test piece first (each joint at two or three clearances: axle pin, leg pin, cover slide, tray groove, slot, insert
  hole, nose ridge), so the big parts are printed with fits that are known to work on his printer. (4)
- Simpler PPA-CF parts, fewer supports, nothing thin that gets handled (tabs 2 mm or more), every part with a flat side to print
  on. (3, 10, 11, holder orientation)
- Fix the thin spots left from v36: the two 1.0 mm walls (keel centre line, holder front wall) and the leg plug's thin edge.
Space, weight, wiring
- Use the empty space at the front where it holds things; recheck weight and balance. (8)
- Keep room for the wiring and recheck it with the real wire list. (9)
Drills
- Sharp tips with the thread down to the point: done 20 Dec. (12) Watch the sharp tips when the dart is reeled home (the launcher may
  need a lead-in).
Launcher (after the dart)
- Pusher 8 mm aft, line on the centreline, follow any move of the line's tie point, regenerate the dart model in base and recheck.
Checks before sending
- Collision sweep, launcher fit, stresses by hand, flight and righting sims sanity-checked; then a PLA test print before PPA-CF.
