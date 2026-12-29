# The numbers of the machine, in one list

Made by `docs/build/machine_numbers.py`. **Change nothing here by hand.** Each number is read from the one file named beside it, and a test stops when that file says something else.

**None of them was measured on our machine.** Nothing has been thrown, drilled or pulled yet. A plastic test build of the dart is printed, the launcher is only drawn. "Calculated" means a sum, "simulated" a computer playing it, "guessed" that nobody knows yet. The numbers of the soil and sand tests stand in [TEST_NUMBERS.md](build/TEST_NUMBERS.md), more numbers of the dart in [DART_NUMBERS.md](build/DART_NUMBERS.md).

| What | Number | How we know it | Comes from | Since |
|---|---|---|---|---|
| Dart, weight | **255 g (round 11: 258 g)** | calculated | [mass_props.json](../kedge/out37/mass_props.json) | 23 Dec 2026 |
| Dart, length | **160 mm** | calculated | [V37_PROGRESS.md](../kedge/V37_PROGRESS.md) | 20 Dec 2026 |
| Launcher with its motor | **about 6 kg (5.6 to 6.5)** | calculated, the motor's weight is guessed | [ROVER_FIT.md](rover/ROVER_FIT.md) | 23 Dec 2026 |
| Launcher's motor, weight | **1.28 kg, from a shop list** | guessed | [ROVER_FIT.md](rover/ROVER_FIT.md) | 23 Dec 2026 |
| Launcher's floor plate | **239 x 279 mm** | calculated | [D51.md](../base/spec/D51.md) | 22 Dec 2026 |
| Rail stands at | **34 degrees** | set by us | [RANGE_NOTE.md](../base/out/d51/physics/RANGE_NOTE.md) | 8 Dec 2026 |
| Energy in 1, 2, 3 springs | **4.9, 9.9, 14.8 J** | calculated from the maker's numbers | [RANGE_NOTE.md](../base/out/d51/physics/RANGE_NOTE.md) | 23 Dec 2026 |
| Speed with 1, 2, 3 springs | **3.8, 6.0, 7.2 m/s** | calculated | [RANGE_NOTE.md](../base/out/d51/physics/RANGE_NOTE.md) | 23 Dec 2026 |
| Throw from the rover, with line, 1, 2, 3 springs | **1.7, 3.5, 4.8 m** | calculated | [RANGE_NOTE.md](../base/out/d51/physics/RANGE_NOTE.md) | 23 Dec 2026 |
| The same on the floor, with line | **1.6, 3.4, 4.7 m** | calculated | [stages.py](../base/tools/stages.py) | 23 Dec 2026 |
| The same on the floor, dummy without line | **1.8, 3.9, 5.4 m** | calculated | [stages.py](../base/tools/stages.py) | 23 Dec 2026 |
| The motor held still | **6 N m (4.5 to 12)** | guessed | [ASSUMPTIONS.md](../base/spec/ASSUMPTIONS.md) | 22 Dec 2026 |
| Pull limit in the program | **40 N, at most 50 N** | set by us | [params.py](../base/spec/params.py) | 8 Dec 2026 |
| The winch without a program | **pulls 149 to 202 N, then pins break or the motor stops** | calculated | [RANGE_NOTE.md](../base/out/d51/physics/RANGE_NOTE.md) | 23 Dec 2026 |
| Rope test of the black dart | **80 N, 5 seconds** | set by us | [round37.py](../kedge/round37.py) | 23 Dec 2026 |
| Drills get past 2 cm in settled, moist garden soil | **hardly ever to nearly always, by how hard the top 5 cm are (10 to 30 of 100 with the old guess); all the way in 0 to about 16** | calculated, for the leg out in front | [SECOND_CHANCE.md](next_version/drill_bite/second_chance/SECOND_CHANCE.md) | 29 Dec 2026 |
| Hold in settled, moist soil, drills all the way in | **38 N (20 to 60)** | calculated | [SOIL_CHECK.md](../kedge/soil/SOIL_CHECK.md) | 23 Dec 2026 |
| Hold in a dug bed, all the way in | **17 N (10 to 28)** | calculated | [SOIL_CHECK.md](../kedge/soil/SOIL_CHECK.md) | 23 Dec 2026 |
| Hold in damp sand, all the way in | **14 N (8 to 25)** | calculated | [SOIL_CHECK.md](../kedge/soil/SOIL_CHECK.md) | 23 Dec 2026 |
| Hold in dry sand, all the way in | **6 N (3 to 14)** | calculated | [SOIL_CHECK.md](../kedge/soil/SOIL_CHECK.md) | 23 Dec 2026 |
| Hold in settled soil at the depth it really reaches | **2 or 5 N, by two sums** | calculated | [HOLD_THERE.md](next_version/drill_bite/hold_there/HOLD_THERE.md) | 24 Dec 2026 |
| Time to drill in | **9 to 15 seconds** | calculated | [second_sums.md](review/second_sums.md) | 23 Dec 2026 |
| Stands up on smooth ground, up to 15 degrees | **1409 or 1410 of 1410 landings** | simulated | [REPORT.md](../kedge/sim_righting/ground_check/REPORT.md) | 23 Dec 2026 |
| Pull that tips a 5 kg rover, wheels 30 cm apart | **about 27 N** | calculated | [ROVER_FIT.md](rover/ROVER_FIT.md) | 23 Dec 2026 |
| The rope leaves the rover | **55 cm above the ground** | calculated, the rover's height is guessed | [ROVER_FIT.md](rover/ROVER_FIT.md) | 23 Dec 2026 |
| Pull for a rover dug in to its axles, wheels dead | **1.3 times its weight (0.5 to 2.3)** | calculated from guesses | [HOW_HARD_SOURCES.md](report/HOW_HARD_SOURCES.md) | 24 Dec 2026 |
| The same, wheels turning slowly | **0.43 times its weight (guess) or 0.9 times (sand grains), 5 kg sunk to the axles** | calculated from guesses | [RESULT.md](report/paper/where_it_helps/system/RESULT.md) | 29 Dec 2026 |
| Thrown scoop, 104 g, dry sand: holds after | **12 to 17 of 100 throws** | calculated | [THROWN.md](next_version/scoop_tips/THROWN.md) | 24 Dec 2026 |
| Scoop laid down by hand, 140 g, dry sand: holds | **10 to 100 of 100, we plan with 85** | calculated | [THROWN.md](next_version/scoop_tips/THROWN.md) | 24 Dec 2026 |
| Missions with the thrown 104 g scoop, 3 kg rover | **9 to 13 of 100 free it** | calculated, two of the four factors guessed | [missions.txt](next_version/scoop_tips/missions.txt) | 24 Dec 2026 |
| Of 100 imagined places, 3 kg rover | **no machine 58, scoop laid by hand 32, screw 10** | calculated from guesses | [README.md](next_version/which_way/README.md) | 24 Dec 2026 |
| Whole missions with all three programs, dart program 5.1 | **23 of 23 pass: 22 to the end, 1 stops on purpose** | simulated, a pretend machine | [COMPARED.md](../systest/results/COMPARED.md) | 24 Dec 2026 |
| Plough of a university team, dry sand | **75 N (58 to 90)** | measured by others | [README_long.md](README_long.md) | 2025 |

"Since" is the day the number came into that file in this form.

## Old numbers

You find one of these in a paper, and it does not say "old"? Then the paper is behind.

| Old | Today |
|---|---|
| 18.1 J, 8.2 m/s, 5.8 m with three springs | 14.8 J, 7.2 m/s, 4.8 m |
| 12.1 J, 6.85 m/s (the launcher of November) | that launcher is gone |
| slowly turning wheels need 0.3 times the weight (0 to 0.8) | 0.43 by a newer guess, 0.9 by sand grains, for 5 kg sunk to the axles |
| holds 49 N in settled soil, 17 N in dry sand | 38 N and 6 N, only with the drills all the way in |
| "the winch stalls at about 75 N" | only the program keeps the pull low |
| rope test 150 N | 80 N |
| strong dart, drills in the ground: stop at 8 kg | 4 kg. Only the test of the rope's post still goes to 8 kg: a hand holds the body, the drills carry nothing |
| stands up in all 170, or all 125 landings | 1409 or 1410 of 1410 on smooth ground, less on rough ground |
| the small cart in salt, print 04 | left the plan |
| a thrown scoop frees the rover in about half of the missions, 54 of 100 | 9 to 13 of 100 with today's light scoop |
| of the scoop's 32 places 16 are for throwing | none, all 32 are laid down by hand |
| a scoop laid down by hand holds in 86 to 100 of 100 | 10 to 100 of 100, we plan with 85 |
| the drills get past 2 cm in 9 to 21 of 100 settled garden soils | hardly ever to nearly always, settled and moist, by how hard the first 5 cm are |
