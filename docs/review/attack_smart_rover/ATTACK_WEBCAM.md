# Attack on the webcam's early warning "DIGGING IN"

24 December 2026. `jetson_smart` as in dart-v1. My own program draws the videos (`evidence/hard_clips.py`; of theirs I used only the numbers of the lens). For each condition: 12 minutes of normal driving on straight lines and 24 times digging in, same slip as theirs (everything lost in 1.5, 3, 5 or 7 s). **SIMULATED. No real rover, no real garden.**

**In short.** The program is better than its own "kinder than a garden" says. Twelve of fourteen conditions leave it nearly untouched. **Grass moving in wind breaks it** when the rover drives slowly. **Hard shaking is second**, far behind. Pointing the camera steeper does not cure wind, mounting it low makes things much worse. A light breeze, a stiff mount and a warning that nobody trusts on long grass are the cure.

![The fourteen conditions, one picture of each](img/conditions.jpg)

## 1. What their evidence is

- The **750 clips** test "STUCK", not the early warning. The early warning rests on **48 clips** and on made-up slip laid over real camera noise of a robot that never got stuck, 9 minutes in all. So the thin part is exactly the new part.
- On my clean clips I get the same as they do: 12 of 12 slow cases warned 2 seconds ahead, 0 false alarms. Two independent drawers agree.

## 2. Counts

False alarms in 10 minutes and share of missed cases, with 95 % ranges. "Missed" = no warning between the first slip and the stop. **All misses without a remark are cases that dig in within 1.5 s: no program can warn there.**

| Condition | False alarms | Missed of 24 | 2 s ahead, slow cases | Remark |
|---|---|---|---|---|
| Clean | 0 (0 to 3.1) | 5 (7 to 42 %) | 12 of 12 | |
| Motion blur, 33 ms | 0 | 4 | 12 | |
| **Grass in wind, tips move about 1 to 3 cm** | **20.8 (14 to 31)** | 3 | 10 | 5 of 12 films, all but one alarm below 0.19 m/s |
| Own shadow | 0 | 5 | 12 | |
| Sun into the lens | 0 | 4 | 12 | ground still visible |
| **Shake with rolling shutter** | **2.5 (0.5 to 7.3)** | 2 | 10 | STUCK not said in 4 of 24 |
| Wheel in the picture | 0 | 5 | 12 | |
| Low light, much noise | 0 | 2 | 11 | sees only 56 % of the time, STUCK not said in 3 |
| Plain sand | 0 | 5 | 12 | my sand still has grains; a truly smooth one was not tried |
| Camera 10 degrees off | 0 | 5 | 12 | speed shown 0.7 or 1.6 times too high |
| Pictures missing | 0 | **8 (16 to 55 %)** | 11 | 2 of them dig in over 3 s; STUCK not said in 4 |
| Rover sinks and tips while it digs | 0 | 0 | 12 | |
| 30 pictures a second, as the demo really runs | 0 | 0 | 12 | their clips all had 10 |
| Garden afternoon, eight things together, milder | 0 | 3 | **6** | 1 miss digs in over 3 s; the warning often comes later |

*Ranges are wider than they look for wind: alarms come in bunches from the same films. "STUCK not said" = not within 4.5 s after the stop. The difference 8 against 5 for missing pictures can be chance.*

## 3. Simple cures

| Tried on wind | False alarms | Missed | | Tried on shake | False alarms | STUCK not said |
|---|---|---|---|---|---|---|
| as it was | 20.8 | 3 | | as it was | 2.5 | 4 |
| **a third of the wind** | **0** | 0 | | **half the vibration** | **0** | **0** |
| **0.30 m/s** | **0.8** | 0 | | 0.30 m/s | 0 | 3 |
| 0.10 m/s | **77** | 4 | | 30 degrees down | 1.7 | 6 |
| 30 degrees down | 18.3 | 2 | | | | |
| 30 degrees down, 25 cm high | 0, but **blind** | **13** | | | | |

- **Why:** a bent blade moves with some centimetres a second. At 0.3 m/s that is little, at 0.1 m/s it looks like half of the way. Height and angle do not change that.
- **A trap:** driving slowly is right on sand (it wins time) and wrong on windy grass (false alarms). Both are true: **slow on sand, and there believe the warning. On long grass in wind do not believe it.**
- **No cure needed** for sun: a hood was not tried, the sun did nothing as long as the ground could be seen.

**No quick cure in the program found.** I looked if the jumping of the seen speed gives the wind away. It does not: it scatters by 9 to 22 % in wind, but by 22 to 30 % with missing pictures and up to 74 % in the garden afternoon, where no alarm was false. Silencing the warning there would silence good ones. An honest line on the screen would help: "long grass and wind: may be wrong".

## 4. "About one turn": do I believe it?

**The direction yes, the number no.** I believe "a few turns at most in loose dry sand, and ribs dig faster". "About one" hangs on one guess, how hard the motor can push. With their own sum 2 and the smooth cart wheel (`evidence/turns.py`):

| Motor pushes, share of the weight | 0.2 | **0.3 (their guess)** | 0.4 | 0.5 |
|---|---|---|---|---|
| Turns until it cannot get out | 0.3 | **1.3** | 3.7 | 8.0 |
| Ribbed wheel | 0.04 | 0.2 | 0.5 | 1.1 |

Their guess for rolling moves it as much (0.3 to 2.3 turns). Sum 1 proves too much: by it this narrow wheel cannot even drive off on fresh sand, so it cannot say when it stops being able to. The one measured case (mini rover, about 3.5 turns until it stood) lies above their best guess for ribs. Their page says most of this itself. **Better sentence for the student: "between a tenth of a turn and several, so stop at once, do not count."** The test with the cart decides it, and the push of the real motor should be measured the same day with the luggage scale.

## 5. Not checked

Curves and turning on the spot (all my films go straight, as theirs), bumps and slopes, leaves and people walking through, rain on the lens, real webcam focus hunting, speed on the Jetson.
