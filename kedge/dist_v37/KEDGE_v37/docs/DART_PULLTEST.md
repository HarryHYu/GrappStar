# KEDGE v36 yard pull test (luggage scale)

What it answers: how hard the rover can pull on the line before the anchored dart moves, in your own soil. The
simulation cannot answer this (its soil is a simple capped spring), so this test sets the reel's tension limit.

Simulation for comparison (kedge/sim_righting/v36_check/v36_righting_tow.json): moist loam, the dart starts to slide at
about 45 to 52 N (median 49 N), dry sand about 17 N. Before it slides it pitches nose up about 12 to 13 degrees about its
heel. The pods are pushed onto their printed stops (about 200 N on each stop at a 75 N pull); the deploy worm carries
nothing.

## What you need

- Luggage scale, 0 to 50 kg (reads in kg: N = kg x 9.8). A phone to film the scale and the dart.
- The same Dyneema line the rover uses, a 2 m piece, tied through the tail plate as on the run sheet.
- A tent peg or a stake to tie the far end of a guide line to, a tape measure, gloves.
- The dart charged, the pods and leg fitted, WiFi on (the web page shows its pitch, the "b" key on Serial too).

## Set up

1. Pick flat ground: one patch of moist loam (garden bed), one of dry sand or dry dirt if you have it.
2. Lay the dart on its belly, pull the power loop plug in, run the auto sequence from the web page (or keys 1 then 3:
   pods down, drills in) until both drills stop. Check that both augers are in about 40 mm.
3. Tie the line to the scale's hook. Stand 3 m behind the dart, in line with it. Hold the scale about 40 cm above the
   ground (the rover's reel height): the pull then rises a little, as in real use.

## Pull

4. Start the phone video. Pull slowly and steadily, so the reading climbs about 5 N (0.5 kg) a second. Do not jerk.
5. Watch the dart's nose. Stop at the first of these and note the scale reading (most scales hold the peak):
   - the dart slides back (the tail moves toward you), or
   - the nose lifts more than about 15 degrees (the web page pitch, or by eye: the nose clearly off the ground), or
   - the scale reaches 8 kg (about 80 N): stop there, that is past the stops' design load (75 N).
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
