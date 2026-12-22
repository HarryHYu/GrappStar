# KEDGE yard tests: do the drills go in, and how hard can the rover pull (v37)

Two tests. Do test 1 first: if the drills do not go in, there is nothing to pull on.

# Test 1: do the drills go in?

Why: the pods swing down round a fixed hinge, so the pod motor cannot push a drill along its own length. All the drill tip gets is
the dart's weight, and that is not much: about 0.2 N (20 g) along each drill. A gentle pull on the line helps a lot, because the
tips point back toward the rover and dig in like a ship's anchor: pulling with 2 N (200 g) gives about 1.3 N along each drill, 3 N
about 1.8 N. More than about 5 N (500 g) and they start to skate out. (Worked out by hand in entry37.py; real soil decides.)

## 1a. One drill in your hand (no dart needed, 5 minutes, do it as soon as one drill is printed)

1. One drill motor with its printed screw on it, turned the way that screws INTO the ground (key 3 on the web page, or its two
   wires on the 2S pack; swap them if it screws out). The right pod's screw turns clockwise seen from the motor.
2. Practise on a kitchen scale (motor off): press the tip down until it reads 20 g, then 150 g, then 300 g. Remember how each feels.
3. In the garden, motor running, lean the drill over so it is about halfway between flat and 45 degrees, tip on the soil.
   Press as hard as "20 g", then "150 g", then "300 g". Count the seconds until the screw pulls itself in.
4. Do it in: bare garden bed, lawn, dry hard dirt. Then once more standing at 45 degrees.

| Soil | Lean | 20 g | 150 g | 300 g | What the tip did (bites, wanders, just digs a hole) |
|---|---|---|---|---|---|

Good: it pulls itself in within about 5 seconds at 150 g in the garden bed. If it only bites at 300 g or never, send the table and
a video before printing more: the screw's tip is quick to change, the rest of the dart stays.

## 1b. The whole dart, line slack

1. Lay the dart on its belly, line slack, run the auto sequence (or keys 1 then 3). Film from the side, close to the ground.
2. What should happen: the tips touch, the tail lifts a little, the screws bite, and the dart creeps BACK (tail first) by up to
   about 10 cm while the pods finish swinging and the tail comes down flat again.
3. If the tail stays up in the air and the drills only scratch: that is the case the gentle pull is for. Go to 1c.

## 1c. The whole dart, gentle pull

1. Same as 1b, but hold the line about 1 m behind the dart, low, and pull gently toward you the whole time the drills run: about
   200 to 300 g on the luggage scale (it feels like almost nothing). Follow the dart as it creeps back, keep the line just tight.
2. Repeat at about 500 g and about 1 kg.

| Soil | Pull (g) | Went in? (how deep, mm) | Seconds | Dart crept back (mm) | Notes |
|---|---|---|---|---|---|

What to do with it: the pull that works best is what the rover's winch should copy while the dart drills. Send me the table.

# Test 2: how hard can the rover pull? (luggage scale)

What it answers: how hard the rover can pull on the line before the anchored dart moves, in your own soil. The
simulation cannot answer this (its soil is a simple capped spring), so this test sets the reel's tension limit.

Simulation for comparison (kedge/sim_righting/v37_check/v37_righting_tow.json): moist loam, the dart starts to slide at
about 45 to 52 N (median 49 N), dry sand about 17 N. Before it slides it pitches nose up about 12 to 13 degrees about its
heel. The pods are pushed onto their printed stops (about 200 N on each stop at a 75 N pull); the deploy worm carries
nothing.

## What you need

- Luggage scale, 0 to 50 kg (reads in kg: N = kg x 9.8). A phone to film the scale and the dart.
- The same Dyneema line the rover uses, a 2 m piece, tied round the printed post inside the tail as on the run sheet (steps 4.18, 4.19).
- The line pull test at the end of run sheet section 9 done first (40 N on a PLA frame, 150 N on PPA-CF). On a PLA frame stop test 2 at 4 kg.
- A tent peg or a stake to tie the far end of a guide line to, a tape measure, gloves.
- The dart charged, the pods and leg fitted, WiFi on (the web page shows its pitch, the "b" key on Serial too).

## Set up

1. Pick flat ground: one patch of moist loam (garden bed), one of dry sand or dry dirt if you have it.
2. Lay the dart on its belly, pull the power loop plug in, run the auto sequence from the web page (or keys 1 then 3:
   pods down, drills in; pull the line gently as in test 1c if that worked better) until both drills stop. Check that both augers
   are in about 40 mm.
3. Tie the line to the scale's hook. Stand 3 m behind the dart, in line with it. Hold the scale about 40 cm above the
   ground (the rover's reel height): the pull then rises a little, as in real use.

## Pull

4. Start the phone video. Pull slowly and steadily, so the reading climbs about 5 N (0.5 kg) a second. Do not jerk.
5. Watch the dart's nose. Stop at the first of these and note the scale reading (most scales hold the peak):
   - the dart slides back (the tail moves toward you), or
   - the nose lifts more than about 15 degrees (the web page pitch, or by eye: the nose clearly off the ground), or
   - the scale reaches 8 kg (about 80 N; 4 kg on a PLA frame): stop there, that is past the stops' design load (75 N).
6. Pull the line slack. Look at the pods: both should still be at their deploy stops, the caps tight, nothing cracked.
7. Repeat 3 times in new spots in the same soil. Then the other soil.

## Write down (one line per pull)

| Soil | Pull | Peak (kg) | Peak (N = kg x 9.8) | What stopped it (slid / nose up / 80 N) | Auger depth before (mm) | Notes |
|---|---|---|---|---|---|---|

## What to do with the result

- Take the lowest peak in a soil and set the reel's tension limit to about 80 percent of it (reel firmware: `l<N>`,
  for example `l35` for 35 N). Over the D51 base's 50 N cap there is nothing to change.
- If the dart slid much below the simulation (under 30 N in loam), the drills are not holding the dart down: check the
  auger depth and try again with the drills run 2 s longer. Send the video.
- If anything on the pods cracked or a cap loosened, stop and send photos before pulling again.

## Safety

- Gloves on; the line can cut. Stand to the side of the line, not on it.
- Power loop plug out before you touch the augers.
