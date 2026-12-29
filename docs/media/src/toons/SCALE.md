# How hard does it hold, and a bigger one?

The numbers that stand in the pull scene and in the size scene of the film. Calculated, 27 December 2026. No dart has been in soil.

| What | Holds | Where from |
|---|---|---|
| The rope, 1 mm Dyneema | 60 kg | `base/spec/ASSUMPTIONS.md`, "The line" |
| The winch with a full drum, before a pin breaks | 15 kg (149 N) | `base/out/d51/physics/RANGE_NOTE.md` |
| The dart in settled, moist garden soil, both drills all the way in | about 4 kg (38 N, 20 to 60 N) | `kedge/soil/SOIL_CHECK.md` |

So the soil is what lets go first, by far. A stronger rope changes nothing, a bigger or deeper drill does.

## The same dart, bigger

Both ways of `docs/next_version/anchor_b/sums/hold.py` (they share no code), two drills, 40 random soils of each kind, each drill 63 mm long in the soil, 16 mm wide, 50 degrees, everything made longer and wider by the same factor. The middle of both ways, in kg:

| As long as today's dart | Length | Garden soil (range) | Firm lawn | Damp sand | Dry firm sand |
|---|---|---|---|---|---|
| 1 | 16 cm | 2.7 (1.6 to 3.9) | 6.2 | 0.8 | 0.3 |
| 2 | 32 cm | 12 (7 to 17) | 26 | 4.6 | 2.4 |
| 2.5 (the one in the film) | 40 cm | 19 (11 to 26) | 41 | | |
| 3 | 48 cm | 28 (17 to 39) | 60 | 13 | 7.8 |
| 4 | 64 cm | 53 (32 to 72) | 110 | 26 | 18 |

- The film says "about 20 kg" and "about 50 kg", in garden soil, by our sums.
- This way gives 2.7 kg for today's dart, the other check 3.9 kg. So the bigger numbers are rather low than high.
- When the length doubles, the hold grows about 8 times in dry sand and 4 to 5 times in garden soil. The weight grows 8 times: today 0.26 kg, at 2.5 times about 4 kg, at 4 times about 16 kg if everything simply grows.
- Whether the drills get all the way in is another question. In firm lawn they probably stop half way.

## Corrected on 29 December 2026: the drill is 13 mm now, not 16

The table above was summed with the older drill (16 mm wide, 63 mm in the soil). The drawing has 13 mm and 65 mm since round 11. The same two ways again, the middle of both, in kg:

| As long as today's dart | Garden soil (range) | Firm lawn | Damp sand |
|---|---|---|---|
| 1 | 2.5 (1.5 to 3.9) | 5.7 | 0.8 |
| 2 | 11 (6.5 to 16) | 24 | 4.2 |
| 2.5 (the one in the film) | 17 (11 to 26) | 38 | 7.3 |
| 3 | 26 (16 to 39) | 55 | 12 |
| 4 | 49 (31 to 72) | 101 | 24 |

- About 8 % less than before. The film's "about 20 kg" and "about 50 kg" stay: both are well inside the range.
- **A grain simulation grows faster than these sums** ([RESULT.md](../../../report/paper/grains/scale/RESULT.md), simulated, not measured): 3.7 to 4.4 kg today, 33 to 36 kg at 2.5 times, 99 to 107 kg at 4 times. Its hold grows with the length to the power 2.35, our sums with 2.15. That is no reason to raise the film's numbers: drilling in is left out there, and nobody has shown that a big dart gets its drills in.
