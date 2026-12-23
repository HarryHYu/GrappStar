# Every printed PLA part: what loads it, and may it be lighter?

Hours: each part sliced alone in Bambu Studio 02.09.02.65, all solid, "Generic PLA" (CALCULATED). Loads and factors: `base/out/d51/physics/holds.json`, `docs/review/launcher_weight.md` (weight study), decisions D62 to D64. Factor = what it holds divided by its load, the project wants 1.5 (1.3 at a single hot point). "How sure": **sum** = a hand sum or cube model exists, **judged** = no sum, decided from what the part does.

**There is no guard on this launcher.** What catches the flying sled: the two ears of the front rail with the soft rings, then the side plates, then the two bridges on the deck. What holds it back: the red bar and the brake in the big gear. What catches a broken spring is a loop of line. All of these stay solid.

| Part | Hours | Load, where | How sure | Class |
|---|---|---|---|---|
| Side plates, left and right | 5.3 + 5.1 | sled's stop, 512 N; hottest at the rear foot, factor 1.4 | sum | solid |
| Front rail | 8.8 | the ears catch the sled; its front end holds the springs; screws | sum: solid 2.6, light 1.6 at the ears (640 N, weight study) | solid |
| Rear rail | 6.2 | red bar's windows, winch's screws, square lugs | sum: solid over 20, light about 10, only with the long bar on | solid (bar, screws) |
| Red bar | 1.0 | holds the drawn sled, 3 springs, up to 10 minutes; factor 15.7 | sum | solid |
| Big gear, drive gear | 4.4 + 1.1 | teeth, one-way bearings, the brake | sum | solid |
| Ring with nose, plain ring | 0.4 + 0.5 | keep the gears in place | judged | solid (nothing to win) |
| Winch frame, drum, collar, shaft, bearing plate | 3.8 + 1.2 + 0.9 + 2.1 + 0.3 | pull of the line, 50 N, sums at 75 N | sum | solid |
| Hand crank, extension | 2.0 + 0.9 | the hand; sudden and not known | judged | solid |
| Square blocks (2), pins (4) | about 0.8 | winch on rail; springs (black ones only) | sum | solid |
| Sled, yoke, gear axle, sleeve in PLA | 2.6 + 3.7 + 1.6 + 1.9 | only turned by hand, never a spring (D64); replaced by black ones | judged | solid: lighter saves 1.7 h of 9.7, and a light copy with a spring on it by mistake is worse |
| Dummy dart | 5.7 | must weigh 255 g | it has to be full | solid; needed only before the first shot |
| Big deck tile | 11.5 | bridge and foot (stop), 4 screws of motor plate and gear stand (fuse breaks, 249 N each) | sum, `deck_fem.py`: worst place 1.6 solid, 1.4 light with solid blocks | solid; the only part where part infill is offered as an option |
| Small deck tile | 3.3 | the other bridge, near the middle of a narrow tile | sum: 1.54 solid, 1.43 light | solid: under 1.5 for 40 minutes |
| Gear stand | 6.6 | leans when the winch pulls; light it goes over its limit | sum | solid |
| Motor plate | 5.3 | gears move apart when the fuse breaks: 1.6 mm solid, 2.3 light | sum | solid |
| Main gear, three equal gears | 6.1 + 3 x 1.3 | teeth | sum | solid |
| Long bar, small gear, motor shaft, main shaft, winch gear | 1.3 + 0.9 + 1.0 + 1.4 + 1.2 | teeth, twist | sum | solid |
| Contact levers (3) | 3 x 0.3 | bend | judged | solid |
| Electronics box, lid, small bar | 4.6 + 1.4 + 0.2 | none, only a cover | judged | cover. 3 walls and 15 % would save 1.0 h: its walls are thin already. Not worth two more new files |

TPU and black (PPA-CF) parts were not touched: they catch, slide or carry the springs.
