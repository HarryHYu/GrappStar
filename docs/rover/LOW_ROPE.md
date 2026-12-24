# The rope pulls too high: what helps?

24 Dec 2026. **Everything here is calculated. Nothing was built, pulled or fired.** Sums: [`sums/low_rope.py`](sums/low_rope.py).

**Answer: leave the rope where it is. Put two sticks under the rover, each with a flat shoe on its end.** A 5 kg rover (30 cm between its axles) then tips at 69 N, not at 27 N, and the full 40 N of the winch may be used.

![Now, a low hook, two sticks with shoes](low_rope.png)

## Why the rope can't go low

1. **By itself: no.** The rail is fixed at 34 degrees, it can't sink. A tight rope runs straight from the launcher's nose to the dart. Over a low hook at the front it hangs 39 cm too high and never drops in.
2. **By hand into a low hook: no.** The rope would bend by 144 degrees round the nose and by 108 at the hook. Of 40 N from the winch only 13 to 21 N arrive at the dart (friction 0.15 to 0.25). Today it is 33 to 36 N.
3. **And it is dangerous.** The rope would push the sled back from a pull of 3 to 5 N on (two springs). The sled can't come back by itself: the winch would draw the springs while people stand there. The red bar doesn't stop this, it only blocks a drawn sled.
4. **With rollers beside the nose: possible, not better.** An arm on the rail with one roller, another roller low in front: no push on the sled, little friction. But it hangs on the end of the PLA rail with about 60 N, must stand clear of the flying dart, has to be put on after every shot and off before the dart comes home. All that for the same 40 N.
5. **Down from the drum, under the rail: no.** The rope goes through a closed ring in the yoke. You would untie the dart after every shot ([ROVER_FIT.md](ROVER_FIT.md), 5.4b).
6. **Two sticks:** nothing at the launcher changes. The way of the dart, the shot, the rope and all plates stay as they are.

## The numbers

| Rover, 30 cm between axles | tips now | allowed now | tips with sticks | allowed with sticks | both shoes carry at 40 N |
|---|---|---|---|---|---|
| 3 kg | 22 N | 15 N | 56 N | 37 N | 51 N |
| 5 kg | 27 N | 18 N | 69 N | 40 N | 36 N |
| 10 kg | 40 N | 27 N | 101 N | 40 N | 0, it doesn't tip |

Allowed is two thirds of the tipping pull, never over 40 N. Level ground, dart 4 m away. How much the dart itself holds is another question: 38 N in settled soil, 6 N in dry sand (both calculated).

## Two things were wrong with the sticks until now

- **Bare stick ends sink.** On loose dry sand the end of a 2 cm stick carries about 2 to 6 N, it needs 18 to 25. A flat board of 7 x 9 cm carries about 50 N, the printed shoe (6 x 8 cm) about 33 (simple soil formula, 30 degrees).
- **The test hid their gain.** The mounting sheet said: read the scale when the rear wheels just lift. With sticks they lift at the same pull as before, by 3 cm, and then the sticks stand on the ground. Now it says: pull on, read when they lift again, stop at 6 kg.

## The shoe

A piece of board, 7 x 9 cm, its front edge sawn slanting, does it. Or printed: [`stick_shoe.py`](../../base/cad/parts/stick_shoe.py), one piece, solid, no support, for a stick up to 22 mm. The stick is tied on with the thin strong rope through two pairs of holes, no screw, no glue. **[Print file for both](../next_version/faster_print/launcher_pieces/not_on_a_plate/two_stick_shoes_PLA.3mf): 1 h 41, 61 g.** 25 N on one corner, on a stone: about 10 N/mm², PLA breaks at about 35. It is in no plate of the launcher.

- **Keep it 10 cm away from the rope.** The dart comes home there. On the left that means outside the wheel. Checked against the whole machine in 1278 states: nothing comes nearer than 8 cm. The dart's way home over the ground is not in that model, so the 10 cm are a rule, not a result.
- One 22 mm stick could take the whole load: 6 N/mm² in the wood at 40 N, pine breaks at about 40.
- If a shoe digs in while you drive, take the sticks off and tie them on only for the pull.

## Not known

The rover: its weight, axles and where a stick can be tied. Wet sand, stones and slopes: not calculated for the shoe. First test: the tipping test of [MOUNTING_SHEET.pdf](MOUNTING_SHEET.pdf), once without and once with sticks.
