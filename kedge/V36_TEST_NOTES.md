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
2. Board trays (the ribbed bottom one and the flat top one). "rather unstable especially the bottom one that clicks".
   They need firm location that still works with imperfect prints (more clearance plus a positive stop or clamp, not a
   snap that depends on exact sizes).
3. The frame (the biggest part) is meant to be PPA-CF. "with pla we already can't ensure quality so with ppacf it'll only
   be worse". Simplify the PPA-CF parts: fewer small features, bigger tolerances, and only put in PPA-CF what needs it.
4. Fits and joints in general. "our intricate parts are barely fitting so u may need to redesign the joints and stuff a bit
   more tolerance". More clearance on every slide, slot and tongue.
5. Taking it apart. "these joints should be much easier to take apart", "shit will break and the last thing we want is not
   even being able to get in". Every joint must come apart easily for repairs.
6. Back plate and the rope. "this is taking literally all the force like i don't like how it's just a cap... the rope should
   be more attached to the body". It is also hard to get in. The line should tie to the frame itself; the back plate should
   become an easy cover. (The other option, making it truly one with the body and strong, he accepts only if it really
   fits and is strong; it does not now.)
7. Nose. "how does the nose even stay there like yeah it fits but how is it joined". Nothing holds it: it sits on a cone with
   0.12 mm clearance and no lock. It needs a real hold that can still be undone.
8. Use the empty space. "there's a lot of empty space that could be used", mainly at the front. Make parts more solid where it
   helps, while keeping weight down and the balance right. (Infill can differ per part, and Bambu Studio can make chosen areas
   denser with modifiers, so local solid areas are possible.)
9. Leave room for the wiring.
10. Small parts snap. "some parts in this design are just too small as well man and they snap when removing supports" (the
    lid's tabs snapped). Nothing tiny that gets handled; design to print with few or no supports.
11. Reduce the complexity of the parts printed in PPA-CF in general.

## Changed now anyway (Harry asked for it straight away, 20 Dec 2026)

12. Drill tips: "why tf is it that round and why does the screw's thread start so high up... make it sharp mate like our main problem
    is entering the dirt in the first place. once we can get the tip in slightly the drill will pull us in". Done: sharp Ø0.6 point and
    the thread runs down the point to 1.2 mm from the tip (only the drill augers changed). Details in V36_PROGRESS.md (20 Dec).

## Still to test (plate U)

Drill arms on their axle pins, the pods swinging and stopping, the caps on the side lobes, the righting leg and its pins and
plugs, the reprinted holder and lid. Add the findings below.

## Findings from plate U

(none yet)
