# How can the dart notice that only one drill holds?

24 December 2026. **SIMULATED, nothing tested.** For "report only" in the dart's program. Nothing in the program was changed.

**Answer: it turns. At 15 N of rope the dart turns by 2.5 to 22 degrees when only one drill holds, and by 1.2 at most when both hold. Limit: 2 degrees. That told 48 of 48 landings with one drill from 24 of 24 with both.**

![Turn of the dart](checks/one_drill.png)

**Why it matters:** at 40 N of rope one drill alone puts 11 to 14 MPa on its sleeve, limit 15 (`socket/SOCKET.md`, the stronger shape since 24 December; before it was 28 to 38). In damp or heat that is no longer much in hand, and one drill alone slips earlier. At 15 N the question does no harm.

## The rule
1. The dart lies anchored, rope slack or under 2 N. Mean heading over 1 second: `H0`.
2. The base pulls slowly to 15 N and holds for 2 seconds. In dry sand only 5 N.
3. Mean heading over the last second: `H1`. Turn = `H1 - H0`, brought to between -180 and 180.
4. **Turn over 2 degrees, either way: "ONE DRILL MAY HOLD ALONE". Do not pull more than 15 N.** Let go, drill again or throw again.
5. During the rest of the pull up to 40 N: nose more than **15 degrees** higher than at `H0`, or leaning more than **6 degrees** sideways: ease off.

| Fact | Value |
|---|---|
| Which way, seen from above | only the LEFT drill holds (your left when the nose points at you): **anticlockwise.** Only the RIGHT one: clockwise. The nose swings away from the drill that holds |
| Sign in the motion sensor | anticlockwise from above is plus, if the chip lies with its top up. Try it by hand on the finished dart |
| Which value | the "game rotation vector" (no compass, motors do not disturb it), already read 50 times a second for the flight log |

## Numbers (loam, 24 random landings each; one alone = 48)

| Rope pull | Both hold, largest turn | One alone, smallest / middle / largest | Nose up, both / one, middle |
|---|---|---|---|
| 5 N | 0.4° | 0.3 / 1.8 / 14.5° | 0.5 / 0.3° |
| 10 N | 0.9° | 1.8 / 4.6 / 21° | 2.0 / 2.3° |
| **15 N** | **1.2°** | **2.5 / 5.6 / 22°** | 3.4 / 5° |
| 20 N | 1.5° | 1.7 / 5 / 21° | 4.7 / 8° |
| 30 N | 2.3° | 0.8 / 6 / 10°, it lets go | 7 / 26° |
| 40 N | 2.8° | | 9 / |

- **Do not ask at 20 or 30 N.** One alone then starts to slip, the dart tips and turns back again.
- **Dry sand, 5 N:** both 0.4 at most, one alone 2.1 to 24 degrees, 16 of 16 found.
- **By hand sum** it should turn 21 degrees, until the holding drill lies in line with the rope. In the simulation it is less, because the holding drill presses the belly on the ground and that rubs.

## Without a sensor: a stick
A thin, light, straight stick (a few grams), 40 cm, on the dart's back beside the leg, two strips of tape. Its end is level with the tail, so 24 cm stand out over the nose. Tape it on after the drilling. A peg in the ground 3 cm beside its tip. Pull slowly to 1.5 kg, in dry sand 0.5 kg, and hold.

| Tip moves sideways (simulated) | Smallest | Middle | Largest |
|---|---|---|---|
| both hold, loam 15 N, 24 landings | 0 | 1 mm | **3 mm** |
| one alone, loam 15 N, 48 landings | **13 mm** | 37 mm | 130 mm |
| both hold, dry sand 5 N, 8 | 0 | 1 mm | 1.5 mm |
| one alone, dry sand 5 N, 16 | 16 mm | 34 mm | 146 mm |

**Limit: 1 cm, a finger's width.** The tip moves **away from the drill that holds.** It shows more than the turn alone (2 degrees would be about 14 mm at 40 cm), because the dart also slides a little to the side. The tip may rise: the nose comes up. Only sideways counts.

## What it can not see
- **A weak drill.** If one holds 40 percent of the other, nothing shows at 15 N (0 of 24). It shows only when it slips: at 40 N the nose goes up by about 26 degrees. That is rule 5.
- **Tail not in line with the rope.** Then the load is not shared evenly even with both drills: up to 10 degrees off 59 to 41 at most, in the one landing with 14 degrees 67 to 33. So the rule "within 20 degrees" protects the drills too, and less is better.
- **Ground harder on one side, stones, a slope, grass.** Not simulated: both may hold and it may still turn a little. That is why it is "report only" until real pulls have shown the true numbers.
- **The sensor.** How exactly it reads a turn of 2 degrees within some seconds was not measured. Test first: leave the dart still for a minute, then turn it by hand along a protractor.

**The base alone can not see it:** the pull on the rope looks the same.

Made with: `checks/one_drill.py` (picture, numbers in `one_drill.json`), `../sim_righting/v37_check/weak_pull/one_drill.mjs` (the pull simulation with each drill's hold set by hand). The strength of the soil there is an input, not a result.
