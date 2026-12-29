# KEDGE yard tests: do the drills go in, and how hard can the rover pull (v37)

Two tests. Do test 1 first: if the drills do not go in, there is nothing to pull on.

# Test 1: do the drills go in?

Why: the pods swing down round a fixed hinge, so the pod motor cannot push a drill along its own length. All the drill tip gets is
the dart's weight, and that is not much: about 0.2 N (20 g) along each drill. A gentle pull on the line helps a lot, because the
tips point back toward the rover and dig in like a ship's anchor: pulling with 2 N (200 g) gives about 1.3 N along each drill, 3 N
about 1.8 N. More than about 5 N (500 g) and they start to skate out. (Worked out by hand in entry37.py; real soil decides.)

## 1a. One drill in your hand

This test has its own sheet: [`testkit/protocols/T1_drill_bite.md`](../testkit/protocols/T1_drill_bite.md), part A, with the table to fill in. Only that sheet counts.

## 1b. The whole dart, line slack

1. Lay the dart on its belly, line slack, run the auto sequence (or keys 1 then 3). Film from the side, close to the ground.
2. What should happen: the tips touch, the tail lifts a little, the screws bite, and the dart creeps BACK (tail first) by up to
   about 10 cm while the pods finish swinging and the tail comes down flat again.
3. If the tail stays up in the air and the drills only scratch: that is the case the gentle pull is for. Go to 1c.

## 1c. The whole dart, gentle pull

1. Same as 1b, but hold the line about 1 m behind the dart, low, and pull gently toward you the whole time the drills run: about
   200 to 300 g on the luggage scale (it feels like almost nothing). Follow the dart as it creeps back, keep the line just tight.
2. Repeat once at about 500 g. **Never more:** until both arms are down on their stops, the pull lands on the small gear of the arm motor.

| Soil | Pull (g) | Went in? (how deep, mm) | Seconds | Dart crept back (mm) | Notes |
|---|---|---|---|---|---|

What to do with it: the pull that works best is what the rover's winch should copy while the dart drills. Send me the table.

# Test 2: how hard can the rover pull? (luggage scale)

What it answers: how hard the rover can pull on the line before the anchored dart moves, in your own soil. The
simulation cannot answer this (its soil strength is a number that was typed in), so this test sets the reel's tension limit.

What we expect (calculated from the soil, never tested; kedge/soil/SOIL_CHECK.md). Write your own guess down before you pull:

| Ground | The dart should start to move at | On the scale |
|---|---|---|
| Freshly dug garden bed | 10 to 28 N | 1.0 to 2.9 kg |
| Settled, moist garden soil | 20 to 60 N | 2 to 6 kg |
| Dry sand | 3 to 14 N | 0.3 to 1.4 kg |
| Damp sand | 8 to 25 N | 0.8 to 2.5 kg |
| Hard or dry ground | no prediction | the drills will probably stop part of the way |

Before it lets go the nose should rise 5 to 15 degrees. (The older "45 to 52 N in loam, 17 N in sand" were not results: the
simulation had been given 25 N and 7 N per drill and gave them back.) The arms are pushed onto their printed stops, the small
arm motor carries nothing. **That is only true when the arms are all the way down, see step 2a.**

## The stick test first (2 minutes, no dart needed)

It tells you how strong your soil is today, compared with another place or another day. Push a round stick, 20 mm thick, 100 mm deep into the ground, upright. Hook the scale to it
right at the ground and pull sideways, slowly, until it moves. Five times in fresh spots, half a metre apart (sheet T9).

| Ground | The stick should give about | It can be anything from |
|---|---|---|
| Freshly dug bed | 31 N (3 kg) | 9 to 55 N |
| Settled, moist soil | 90 N (9 kg) | 21 to 165 N |
| Dry sand | 7 N (0.7 kg) | 3 to 16 N |
| Damp sand | 33 N (3.4 kg) | 9 to 63 N |

All calculated. The stick does not tell you what the dart will hold: that could be a quarter of the stick or one and a half times as
much. After five pulls with the stick and five with the dart in the same soil you know your own ratio.

## What you need

- Luggage scale, 0 to 50 kg (reads in kg: N = kg x 9.8). A phone to film the scale and the dart.
- The same Dyneema line the rover uses, a 2 m piece, tied round the printed post inside the tail as on the run sheet (steps 4.18, 4.19).
- The line pull test at the end of run sheet section 9 done first (40 N on a PLA frame, 80 N on PPA-CF; not 150 N any more: that could start a crack you do not see, up to 24 MPa across the layers with 20 allowed, calculated). The winch itself could pull harder than 80 N: only its program stops it, at 40 N, never over 50 N. **So the first real pull of the winch is never on the dart: a strong post, the luggage scale in the rope, nobody in line with the rope**. **With the drills in the ground the stop is 4 kg, on a PLA frame and on the black one.** The 80 N test is another thing: a hand holds the body, the rope pulls only on its post, and the drills carry nothing.
- A tent peg or a stake to tie the far end of a guide line to, a tape measure, gloves.
- The dart charged, the pods and leg fitted, WiFi on (the web page shows its pitch, the "b" key on Serial too).

## Set up

1. Pick flat ground: one patch of settled, moist soil (not freshly dug), one freshly dug bed, and dry sand if you have it.
2. Lay the dart on its belly, pull the power loop plug in, run the auto sequence from the web page (or keys 1 then 3:
   pods down, drills in; pull the line gently as in test 1c if that worked better) until both drills stop. Check that both augers
   are in about 40 mm.
2b. **Does the tail point to the pull, within about 20 degrees?** A rope 30 degrees to the side leaves only 57 to 65 % of the hold (calculated, docs/review/attack_dart). Write the angle down with every pull.
2a. **Look at both arms from the side: are they all the way down, resting on their printed stops?** The web page must say `ANCHORED`, `ARMS DOWN, NOT PULLED YET` and `arms on their stops`. With `NOT SURE it is in the ground`: not harder than 0.5 kg. With `NOT IN the ground`: no pull, RELEASE, new spot. If it said that the
   drills stopped early, or the arms look half way, do not pull harder than 0.5 kg. Then the pull lands on the small gear of the
   arm motor and can break it, and the dart cannot let go any more. Fold it up and try a softer or wetter spot.
3. In a row: dart, line, scale, a second cord. Lead the cord round a strong stake 2 m behind the scale, the scale 4 m from the dart (not more than about 30 degrees to the side: before the drills hold, a sideways pull of 0.3 kg can roll the dart), and pull it from 3 m
   to the side of the row. **Nobody stands in line with the dart:** when it lets go, it flies back along the line, sharp drills and all. The scale hangs between dart and stake, so rubbing at the stake does not change what it shows. Glasses on. Gloves on only after the drills have stopped. Film the scale. Hold the scale about 40 cm above the
   ground: the pull then rises a little, as in real use (the rover's rope starts about 55 cm up, that is the same slope from 4 m away).

## Pull

4. Start the phone video. Pull slowly and steadily, so the reading climbs about 5 N (0.5 kg) a second. Do not jerk.
4b. **Does only one drill hold?** After the drilling and with the power loop plug out: tape a thin straight stick, 40 cm, on the dart's back beside the leg, end level with the tail (not before: the tail lifts while it drills). Push a peg into the ground 3 cm beside its tip; closer, the tip leans on it and shows nothing. Film it from the front, along the stick: the tip also rises about 2 cm, and from the side that looks like a move to the side. **After 1.5 kg let the rope go slack and look at the film before you pull harder.** Nobody kneels there while the rope is tight. **Stop for 2 seconds at 1.5 kg (dry sand 0.5 kg) and measure how far the tip went sideways.**
   Under 1 cm: go on. **Over 1 cm: only one drill holds, the one the tip moved away from. Do not pull harder,** write it down, new spot. One drill alone slips early, and with badly dried plastic it can break at 4 kg (simulated and calculated, `round11/ONE_DRILL_ALONE.md`).
5. Watch the dart's nose. Stop at the first of these and note the scale reading (most scales hold the peak):
   - the dart slides back (the tail moves toward you). **It may slide 3 to 5 cm once, with one small jerk, before it holds** (simulated): note the scale, then go on pulling. Slides on, or slides a second time: stop, or
   - the nose lifts more than about 15 degrees (the web page pitch, or by eye: the nose clearly off the ground), or
   - the scale reaches **4 kg (about 40 N), black or plastic dart**: stop there and write "held 4 kg". That is all the winch's program ever pulls. Above it nobody has tried the drills: calculated, they keep 2 times when one holds alone at 4 kg, not more (`round11/socket/SOCKET.md`). It was 8 kg here before. **Black dart warmer than your hand, or a month in the open: stop at 2 kg** (calculated, `../docs/review/dart11/DRY_WET_HOT.md`).
   - **First the hang test with one spare arm (10 minutes, testkit/hang_test). Until a black arm has held 6 litres: stop at 2.5 kg with the black dart, 2 kg with the plastic one. Calculated, nothing broken yet.**
6. Pull the line slack. Look at the pods: both should still be at their deploy stops, the caps tight, nothing cracked.
7. Repeat 10 times in new spots in the same soil (3 give only a first look). Then the other soil. The full sheet is `testkit/protocols/T2_pull_out.pdf`. **The very first pull of the strong dart has its own page: `round11/first_pull/FIRST_REAL_PULL.pdf`.**

## Write down (one line per pull)

| Soil | Pull | Peak (kg) | Peak (N = kg x 9.8) | What stopped it (slid / nose up / held 4 kg) | Auger depth before (mm) | Stick at 1.5 kg: sideways (mm), to which side | Notes |
|---|---|---|---|---|---|---|---|

## What to do with the result

- Take the lowest peak in a soil and set the reel's tension limit to about 80 percent of it (reel firmware: `l<N>`,
  for example `l30` for 30 N). Over the D51 base's 50 N cap there is nothing to change.
- If the result is below the range in the table, look at the stick test first: is the soil just weak? If the stick was near its middle value
  and the dart was far below its own, check how deep the drills went (about 50 mm is all the way, 46 mm for the plastic dart) and send the video.
- 35 N or more in a dug bed, or 16 N or more in dry sand: the calculation is too careful. Good news, write it down.
- If anything on the pods cracked or a cap loosened, stop and send photos before pulling again.

## Safety

- Gloves on only after the drills have stopped: a turning drill winds a glove in. Then always, the line can cut. Stand to the side of the line, not on it.
- Power loop plug out before you touch the augers.
