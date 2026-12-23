# Second sums: the physics done again

23 December 2026. All of it is calculated. Nothing was fired, pulled or drilled.

**In short.** The formulas of the project hold up. One input does not: **the springs are weaker than the project says.** Its own two maker's numbers contradict its spring law by 17 %. With the maker's values three springs store about 14.8 J, not 18.1 J, and throw about 4.8 m, not 5.8 m. The same mistake makes the pull limit near the rover too high. One more input is wrong: the drills turn at 60 to 70 turns a minute on the dart's battery, not at 100. The holding force stands on soft ground, and the project says so honestly.

## How it was done

- My results were put into git (`own_results_before_comparison.txt`, first commit of this branch) **before** I opened a physics program of the project.
- Not fully blind: the documents that give the inputs also print the project's results. I had read those. Sizes that the documents don't give (spring places, rubber rings, arm, axle) come from the drawings' code.
- My programs share no code with the project: `second_sums/a_` to `d_`. `e_after_comparison.py` was written after the comparison. It holds my corrections and the proofs. Where a table value differs from `a_out.txt` to `d_out.txt`, `e_out.txt` is the later one.
- "Stated springs" = 7 N + 125 N/m (project). "Maker springs" = 4.0 N + 114 N/m (see error 1).

## The table

Difference: my middle value against the project's.

| Quantity | Mine (range) | Project | Difference | Who is right, and why |
|---|---|---|---|---|
| **1 Springs** | | | | |
| Stiffness from wire and coil | 120 N/m (114 to 124) | 125 | -4 % | both possible; the project's own formula gives 131 because it assumes piano wire |
| Stiffness from the maker's data | 114 N/m (104 to 127) | 125 | -9 % | **me** |
| Opening force | 4.0 N (0.6 to 7) | 7 N | -43 % | **me**; it is what the maker's load limit leaves over |
| Force when drawn, one spring | 34 N (34 to 35) | 40.1 N | -15 % | **me**; hardly depends on the opening force |
| Energy, one / three springs | 4.9 / 14.8 J (three: 13.5 to 15.9) | 6.0 / 18.1 J | -18 % | **me**, see error 1 |
| **2 Shot** | | | | |
| Speed, stated springs, 1 / 2 / 3 | 4.3 / 6.9 / 8.1 m/s | 4.2 / 6.8 / 8.1 | 1 to 2 % | both; the project's model is right for its springs |
| Speed, maker springs | 3.8 / 6.1 / 7.2 m/s (three: 7.0 to 8.0) | the same 4.2 / 6.8 / 8.1 | -10 to -11 % | **me** |
| Friction, weight and line in the shot, 3 springs | about 2.4 J | 2.4 J | 0 | both |
| Pull of the line in the shot | 6.9 N (5 to 9) | 7.7 and 8.3 | -17 % | project (8.3); it counts rubbing at the drum's hub |
| Sled stop, 3 springs, stated | 640 N (470 to 840), 4 ms | 560 N "at the hardest" | +14 % | open: 560 is a middle value, not the hardest |
| **3 Flight** (from 0.47 m) | | | | |
| Distance, stated springs | 1.9 / 4.3 / 5.8 m | 2.0 / 4.3 / 5.8 | 0 to 3 % | both |
| Distance, maker springs | 1.6 / 3.6 / 4.8 m (three: 4.2 to 5.5) | the same 2.0 / 4.3 / 5.8 | -17 to -19 % | **me** |
| 9 m of line | about 5.8 m goes out, 2.7 m spare | "9 m is enough" | | both; the end is reached only above about 10 m/s, which these springs can't give |
| If the line does stop suddenly | 160 to 195 N on the post | not given | | new; see "not errors" |
| **4 Landing, turning** | | | | |
| Energy at the ground, 1 / 2 / 3 springs | 2.7 / 5.2 / 6.8 J | not given | | |
| Highest bounce | 1 to 8 cm on soil, 20 cm on a hard floor | nearly 0 (put in as 0.02) | | only a throw can tell |
| Leg torque, dart on its back | 0.16 N m, up to 0.20 with rubbing | motor 0.21 at most | | it works, but with little to spare |
| Leg torque, dart on side or belly | under 0.01 N m; it rolls down by itself | | | |
| Leg motor from its current | 0.15 to 0.27 N m | 0.21 | 0 | both |
| **5 Drilling** | | | | |
| Torque, settled soil, one drill | 0.09 N m (0.03 to 0.20) | 0.05 to 0.14 | 0 | both |
| Torque, dug bed | 0.03 N m (0.01 to 0.07) | 0.02 to 0.04 | 0 | both |
| Drill motor: held / at the 67 % stop | 0.15 to 0.23 / 0.10 to 0.14 N m | 0.13 to 0.18 / 0.087 | +20 % | project; a careful value is better here |
| Push along one drill, line 0 / 2 / 3 N | 0.20 / 1.15 / 1.62 N | 0.2 / 1.3 (report), 1.14 (program) | 0 | both |
| Time to drill in | 9 to 15 s | 5.5 s | +60 to +170 % | **me**, see error 3 |
| **6 Holding** (flanks of the soil wedge cracked / holding) | | | | |
| Settled soil | 35 N (16 to 65; limits 22 / 47) | 38 N (20 to 60) | -8 % | both |
| Dug bed | 16 N (7 to 28; 10 / 22) | 17 N (10 to 28) | -6 % | both |
| Damp sand | 14 N (7 to 21; 10 / 17) | 14 N (8 to 25) | 0 | both |
| Dry sand | 4.5 N (3 to 7; 4 / 5) | 6 N (3 to 14) | -25 % | project; the formulas are known to be too low for spikes in sand |
| **7 Winch** | | | | |
| 50 N: drum / main shaft / white wheel | 1.47 / 3.3 (2.9 to 4.3) / 1.4 to 1.6 (1.2 to 2.0) N m | 1.47 / 3.4 / 1.7 | 0 / -4 / -12 % | project for the wheel, I first forgot a bearing |
| Current at 50 N | 4.3 A (2.5 to 6.3) | 4.5 A | -5 % | both, on a guessed motor |
| Pull for each ampere | 18 to 21 N | 16.6 N | +8 to +24 % | project; the gap is only the friction number (0.12 or 0.15) |
| Speed, 0 / 40 / 50 N, full drum | 6.3 / 4.9 / 4.6 cm/s | 5 to 7 empty, 4.5 to 5.4 pulling | 0 | both |
| Main shaft at the draw, 3 springs | 4.4 N m stated, 3.8 maker | 4.6 | -4 / -17 % | both / **me** |
| Volts lost in wires and driver, 50 N | 0.24 V (0.6 V held still) | about 0.35 V | | both small |
| Heat, 2 minutes at 50 N | 3.3 kJ: whole motor +6 K, winding up to +15 K | +8 to 11 K a mission | 0 | both |
| **8 Rover** (wheel base 30, line 55 cm) | | | | |
| Tips at, 3 / 5 / 10 / 15 kg | 22 / 27 / 40 / 53 N (±10 % for 5 cm of height) | 22 / 27 / 40 / 53 | 0 | both |
| 30 degrees, drag 0.2: needed pull | 59 / 73 / 106 / 139 N | 0.67 of the weight | 0 | both; it tips first, at 36 / 43 / 58 / 74 N |
| Stuck on the level (0.6) | 53 / 65 / 94 / 124 N | 58 / 71 / 103 / 136 | -9 % | project; it counts the line's downward part |
| **9 Battery** | | | | |
| One round, motor only | 1.0 Wh (0.7 to 1.8) | 1.1 Wh | -9 % | project; I first had 1.6 |
| Rounds, one every 10 minutes | 11 (9 to 11) | 11 | 0 | both; the computer empties the battery |
| **10 Strength** | | | | |
| Drill arm, 75 N | 11 MPa, factor 5 | not given for the tube | | fine |
| Stop force on one arm, 75 N | 195 N | 197 N | 0 | both |
| Dart axle, 9 mm, 75 N | 11 MPa across layers, factor 2.8 | 6.1 MPa | | fine either way |
| Line post, 75 N | 7.3 MPa, factor 4 (of 30) | 7.9 to 12.1, factor 1.65 to 2.5 (of 20) | | project; more careful |
| Main shaft, 4.6 / 10.2 N m | 2.3 / 5.1 MPa, factor 6 / 2.9 | not given | | fine |
| Winch shaft hexagon, 50 / 149 N | 1.7 / 4.9 MPa, factor 9 / 3 | factor 10 / 4 at the round part | | fine |
| Spring hook (steel), 40 / 34 N | 1270 / 1080 MPa of about 1240 | "4 % over the maker's load" | | **at the limit with the stated force**, fine with the maker's |
| Spring pin, two springs | 1.3 MPa, far away from breaking | | | fine |
| Pin screws | about 24 N of 300 N | 300 N each | | fine; the slot carries the pull, not the screw |

## The real errors

### 1. The springs are too strong on paper (matters most)

`base/spec/params.py:51`, copied to `base/physics/d51.py:96`, `base/physics/common.py:146`, `docs/rover/sums/power.py:17`, `docs/learn/sums.py:31`, `docs/learn/KNOW_YOUR_MACHINE.md:255` and `base/spec/ASSUMPTIONS.md:31`.

**Proof, with the project's own numbers.** The next line, `params.py:52`, says: the maker allows 302 mm and 38.4 N. A spring pulled to 302 mm by the stated law gives 7 + 0.125 x 302 = **44.8 N**. That is 17 % more than the maker says for the same stretch. Both lines can't be true. A stiffness of 0.125 fits only with an opening force of 0.6 N, and 7 N only with 0.104.

**Second source.** A shop lists a rate of 0.65 for this spring. I take it as pounds per inch: 114 N/m. Then the opening force is 38.4 - 34.4 = 4.0 N. My coil formula gives 114 to 124 N/m. I saw the 0.65 only in a search result, because the shop's page would not open. The proof above doesn't need it: **for every opening force from 0.6 to 7 N the maker's point gives 4.5 to 5.3 J a spring, never 6.0.** One thing is assumed: the shop's two limits belong to the same point of the spring.

**Correction until they are weighed:** `k_n_per_mm=0.114, F0_n=4.0`.

| | 1 spring | 2 springs | 3 springs |
|---|---|---|---|
| Energy | 4.9 J | 9.9 J | 14.8 J |
| Speed | 3.8 m/s | 6.1 m/s | 7.2 m/s |
| Distance | 1.6 m | 3.6 m | 4.8 m |

Good side: the drawn force is 34 N, *under* the maker's limit (`ASSUMPTIONS.md:33` says 4 % over), and the motor has 15 % less to do.

### 2. Because of 1: the pull limit close to the rover is too high

`base/spec/params.py:465` to `467` (`tow_cap_m`, "preload 19.9 N") and `firmware/base/grappstar_base/params_gen.h:143` (17.93 N = 0.9 x 19.9, used by the launcher's program); also `base/spec/D51.md`, end of section 6.

While towing, the line pushes the sled backward. Only the springs' rest force holds it. That force is 2 x (4.0 + 0.114 x 23.8) = **13.5 N**, not 19.9 N. With the project's own formula and its margin, two springs fitted:

| Dart away | 1 m | 2 m | 3 m | 4 m | 5 m |
|---|---|---|---|---|---|
| Limit now (N) | 28 | 40 | 47 | 50 | 50 |
| Limit with maker springs (N) | 19 | 27 | 32 | 35 | 37 |

So 40 N is not allowed at any distance the machine can throw with two springs. With three springs the old limits are right (20.2 N). **Correction:** put the measured rest force in. Until then at most 27 N at 2 m and 35 N at 4 m with two springs, half of that with one. If the limit is too high, the sled slides back one or two centimetres. It doesn't fly off.

### 3. The drills turn slower than counted

`kedge/entry37.py:36` (`rpm=100`), `docs/report/GrappStar_Report.md:136`. (`kedge/soil/SOIL_CHECK.md:33` has it right: "at 12 V".)

100 turns a minute is the motor's speed at 12 V. The dart's motors run straight from two cells, 7.4 V (`kedge/CLAUDE.md:133`). That gives 62 turns running free. **Correction:** "about 60 turns a minute free, less in soil; 9 to 15 s to go in", not 5.5 s. If the arms swing down faster than the drills can feed, the points are dragged instead of screwed. So the arm speed should be checked against this.

### 4. Small ones

| Where | What | Correction |
|---|---|---|
| `base/physics/d51.py:140` | With one spring the program puts it 65 mm beside the middle. That is the place of the third spring. The first one sits at 47 mm (`launch_d54.py`, `PIN_YS`, `SPRING_AT`) | side offset 0.047 for one spring; speed +2 to 4 % |
| `base/spec/D51.md:65` | "Pins are printed (12 mm PPA-CF)". The drawing has 8 mm (`launch_d54.py`, `PIN_R = 4.0`) | 8 mm. Still strong enough |
| `base/spec/D51.md:85`, `87`, `106`, `150`; `ASSUMPTIONS.md:146`, `147` | Old results: 8.2 m/s, 6.0 m, 2700 turns, 7.7 N, 28 N. The last run says 8.13, 5.84, 2874, 8.3, 29 | take them from the last run, or better after error 1 |
| `base/physics/common.py:123` | The spring's strength is that of piano wire (2100 MPa). Shops say hard drawn wire (about 1650) | use 1650; the hook is then at its limit at 40 N |
| `base/physics/d51.py`, `E_TPU` and `D51.md:68` | 560 N is called the "hardest guess". Rubber plastic is stiffer in a 4 ms blow, and the moving springs push too | say 640 N, up to 840 N. The bridge on the deck then keeps a factor of 1.6 to 2.1, not 2.4 |

## Not errors, but thin places

- **"The biggest unknown", the drills: is it treated honestly? Yes.** The report says that the bite was never tried, gives the small push (0.2 N, about 1.2 to 1.6 N with a gentle pull) and puts the hand test first. My sums agree. In settled soil the torque can be over the motor's limit, and the documents say that too. Only the time of 5.5 s sounds more certain than it is.
- **The leg has little to spare.** On the back it needs 0.16 N m without any rubbing. The program stops the leg at 150 mA, and there the motor gives about 0.17 N m. Grass, a slope or a weak battery can use that up. The 170 of 170 come from a simulated motor with 0.21 N m.
- **What fails first in the soil?** The project says: always the nose tips up. In my balance the soil itself gives way first in all but the hard lawn. The forces come out alike, the picture does not. Film the pull test from the side.
- **A line that jams on the drum in flight** puts 160 to 195 N on the post in the tail. The post was made for 75 N. In the nylon frame that is about 16 to 19 MPa of 20 to 30. A PLA frame (15) may break. So look for crossed loops before each shot.
- **The motor may be better than guessed.** Its speed and current fit together only if 26 % of the power comes through the worm gear. 30 to 50 % is more usual, so 7 to 12 N m is likely. Shop lists say 15 N m and more.

## Where I was wrong

1. **Winch gears.** I left out the friction of the small gear's shaft and noticed it because the project's loss was much bigger. My fix still gives a little less loss (0.82 against 0.72); the project also counts the second bearing and the worm's push.
2. **Sled stop.** I first let a third of the springs' mass hit the rubber. But the blow lasts 4 ms and a wave needs 20 ms to run through the spring. Corrected from 700 to 640 N.
3. **Battery.** I first had 1.6 Wh a round. I had wound the whole throw home although the tow had already used up part of it, and I had let the motor work hard through the empty part of each step. Corrected to 1.0 Wh.
4. **Holding.** My wedge alone gave 47 N in settled soil, 24 % over the project. That holds only if the side walls of the wedge don't crack. With cracks it is 22 N. The middle of the two is my value. So my sum can't tell 38 N from 30 or 45.

## The three assumptions that matter most, and how to measure them for free

**1. The springs** (energy, speed, distance, pull limit). Hang one spring on a door handle. Hang a bucket on it and fill in 1, 2 and 3 litres of water (weigh the bucket too). Measure the length each time, hook to hook.

| Load on the spring | Stated springs | Maker springs |
|---|---|---|
| 1 kg | 22 mm longer | 51 mm longer |
| 2 kg | 101 mm | 137 mm |
| 3 kg | 179 mm | 223 mm |

2 kg alone decides it. Don't stand under it, wear glasses, stay under 3.5 kg. Do it with each spring.

**2. The soil, and whether the drill bites** (holding force). First the stick: 20 mm thick, 100 mm deep, pull sideways at the ground with the luggage scale, three fresh spots. The dart should hold about 0.4 of it in settled soil, half in a dug bed. Then one printed drill on its motor in the hand, on the kitchen scale first to feel 20, 150 and 300 g. Write down the seconds, the depth and the current. Use the dart's two cells, not 12 V. Expect 9 to 15 s.

**3. The motor** (every pull and every ampere). Clamp a 30 cm arm on the white wheel's shaft and let its end press on a kitchen scale. 3 kg on the scale is 8.8 N m, 2 kg is 5.9 N m. One second only, and read the current. Then count the free turns in 30 s: 22 are expected. Afterwards check newton per ampere at the winch with the luggage scale at 10, 20 and 30 N.

And one that costs a minute: pull the rover's launcher nose level with the luggage scale until the rear wheels lift. That number is the real limit of the winch.

## Files and sources

`second_sums/`: `a_spring_shot_flight.py` (1 to 3), `b_landing.py` (4), `c_soil.py` (5, 6), `d_machine.py` (7 to 10), `e_after_comparison.py` (corrections and proofs). Plain Python, nothing to install, each under a minute. The `_out.txt` files are their printouts.

Looked up. I read these as search results; the pages themselves were not opened:

- Spring, 8.64 lb and 11.9 in: [shop 1](https://www.hardwareandtools.com/century-spring-c-243-5-8-inch-od-extension-spring-uecb-6923.html), [shop 2](https://maycresthardware.com/p/century-spring-extension-spring-count-038594002438). Rate 0.65, body 5.25 in, hard drawn wire: [shop 3](https://www.ebay.com/p/1600880498?iid=282946579430)
- Wiper motors, 15 to 35 N m: [maker 1](https://www.wexcoind.com/_files/ugd/0ecde1_8899e38bf3864a70a7024cda0adf04a8.pdf), [maker 2](https://www.marinco.com/en/82182)
- PPA-CF, 122 MPa along and 30 across the layers: [data sheet](https://cdn.shopify.com/s/files/1/2104/4351/files/Raise3D-Industrial-PPA-CF_TDS.pdf)
- PLA, 58 along and 31 across: one of the studies in the search for printed PLA; I used 15 for safety
- From memory: strength of hard drawn wire, ring and wedge formulas, stiffness of the rubber plastic, soil hardness
