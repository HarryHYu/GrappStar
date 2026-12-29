# Does the toy car drive back out? A prediction, written before the test

29 December 2026. **All of this is a computer simulation. Nothing was tested.** MuJoCo moves the car; **the sand is our own force law** (MuJoCo has no sand, and these are not grains). Code: [sim/](sim/). The tests: [this sheet](DRIVE_BACK.pdf) and [the stuck toy car](../stuck_car/STUCK_CAR.pdf) (branch `dart-v1`).

## The short answer

- **Borrow this toy:** a radio car with **four-wheel drive**, **knobbly wheels about 7.5 cm** high, and tape weight onto it until it weighs **1.2 kg** (low, in the middle between the axles). In the simulation it behaves like the 5 kg rover with 12 cm wheels.
- **Prediction for your ten tries with that toy, dug in to 0.4 of the wheel radius: 7 to 10 get out** (35 of 40 in the simulation).
- Pressed in to 1.0 (to the axle): knobbly 39 of 40, smooth 0 of 40 in the simulation. **We would not bet on either**, see below.
- **With smooth wheels, at 0.4: about 5 of 10**, which the sheet calls "decides nothing".
- **A car with only rear-wheel drive: none** (0 of 40). Check this before you borrow.

## Which toy is like the rover

Keep **weight ÷ (wheel height)³** the same: toy kg = 5 × (toy wheel cm ÷ 12)³. This is for a rover with 12 cm wheels; its real wheels are not known to us.

| Car, wheels 0.4 deep, 40 fillings | wheel | out, smooth / knobbly | pull back ÷ weight | blocked ÷ weight, smooth / knobbly |
|---|---|---|---|---|
| Rover, 5 kg | 12 cm | 22 / 33 | 0.53 / 0.57 | 1.45 / 2.1 |
| Toy, 2.9 kg | 10 cm | 24 / 34 | 0.52 / 0.57 | 1.44 / 2.1 |
| **Toy, 1.2 kg** | **7.5 cm** | **20 / 35** | **0.52 / 0.57** | **1.44 / 2.1** |
| Toy, 0.36 kg | 5 cm | 11 / 30 | 0.54 / 0.58 | 1.43 / 2.1 |

10 cm also matches but needs 2.9 kg, more than a toy motor likes. 5 cm matches less well. **Before the test:** on smooth sand, tie the scale behind the car and give throttle. It should pull at least **0.6 × its weight** (0.7 kg for the 1.2 kg toy); a weaker toy is not the car we simulated. Shape used: axles 1.9 wheel heights apart, wheel width 0.4 of the height, belly 0.4 to 0.7 of the radius above the bottom of the wheels.

## The table

Pulls are in **kg on the scale** for the whole car, middle value of 20 fillings (the rover: 40). "Hole" and "track" are the two depths below the smooth sand, in cm. "Out of 20": all wheels left their holes in 2 seconds backwards at 10 cm/s (rover rows: 40 fillings, halved). The 1.2 kg toy is in the table above.

**† pressed in by hand:** spinning does not get there in the simulation (mostly the belly lands first, at about half a radius; light cars on big wheels hardly dig). **Trust the † rows at 1.0 much less:** a pressed hole has no heap of thrown sand behind it, and the counts jump between 0 and 20 for reasons we would not bet on. Never dig deeper than 5 cm.

| car kg | wheel cm | tread | dug to (radius) | hole cm | track cm | out of 20 | pull back | pull forwards | pull, wheels blocked |
|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 5 | smooth | 0.4 | 1.4 | 0.7 | **6** | 0.26 | 0.32 | 0.69 |
| 0.5 | 5 | smooth | 1 † | 2.3 | 0.7 | **0** | 0.38 | 0.37 | 0.61 |
| 0.5 | 5 | knobbly | 0.4 | 1.4 | 0.8 | **17** | 0.3 | 0.34 | 0.99 |
| 0.5 | 5 | knobbly | 1 † | 2.3 | 0.8 | **18** | 0.38 | 0.37 | 1 |
| 0.5 | 7.5 | smooth | 0.4 | 1.5 | 0.5 | **0** | 0.36 | 0.34 | 0.73 |
| 0.5 | 7.5 | smooth | 1 † | 3.1 | 0.5 | **0** | 0.39 | 0.4 | 0.74 |
| 0.5 | 7.5 | knobbly | 0.4 | 1.5 | 0.5 | **6** | 0.37 | 0.34 | 1.2 |
| 0.5 | 7.5 | knobbly | 1 † | 3.1 | 0.5 | **19** | 0.39 | 0.39 | 1.2 |
| 0.5 | 10 | smooth | 0.4 † | 1.7 | 0.4 | **1** | 0.36 | 0.35 | 0.74 |
| 0.5 | 10 | smooth | 1 † | 4.1 | 0.4 | **0** | 0.4 | 0.4 | 0.86 |
| 0.5 | 10 | knobbly | 0.4 † | 1.6 | 0.4 | **16** | 0.36 | 0.36 | 1.1 |
| 0.5 | 10 | knobbly | 1 † | 4.1 | 0.4 | **13** | 0.4 | 0.4 | 1.2 |
| 1 | 5 | smooth | 0.4 | 1.7 | 1.1 | **1** | 0.62 | 0.68 | 1.1 |
| 1 | 5 | smooth | 1 † | 2.4 | 1.1 | **0** | 0.73 | 0.72 | 1.2 |
| 1 | 5 | knobbly | 0.4 | 1.9 | 1.3 | **15** | 0.61 | 0.7 | 1.5 |
| 1 | 5 | knobbly | 1 † | 2.5 | 1.3 | **5** | 0.72 | 0.73 | 1.6 |
| 1 | 7.5 | smooth | 0.4 | 1.7 | 0.9 | **6** | 0.61 | 0.65 | 1.4 |
| 1 | 7.5 | smooth | 1 † | 3.3 | 0.9 | **0** | 0.76 | 0.76 | 1.4 |
| 1 | 7.5 | knobbly | 0.4 | 1.6 | 0.9 | **12** | 0.63 | 0.67 | 2.2 |
| 1 | 7.5 | knobbly | 1 † | 3.3 | 0.9 | **20** | 0.76 | 0.76 | 2.3 |
| 1 | 10 | smooth | 0.4 † | 1.8 | 0.7 | **0** | 0.72 | 0.67 | 1.5 |
| 1 | 10 | smooth | 1 † | 4.2 | 0.7 | **0** | 0.78 | 0.78 | 1.5 |
| 1 | 10 | knobbly | 0.4 † | 1.8 | 0.6 | **10** | 0.74 | 0.66 | 2.3 |
| 1 | 10 | knobbly | 1 † | 4.2 | 0.6 | **14** | 0.78 | 0.78 | 2.4 |
| 2 | 5 | smooth | 0.4 | 1.7 | -0.1 | **0** | 1.5 | 1.4 | 2.1 |
| 2 | 5 | smooth | 1 † | 2.6 | -0.1 | **0** | 1.6 | 1.5 | 2.2 |
| 2 | 5 | knobbly | 0.4 | 2.4 | 1.9 | **4** | 1.5 | 1.5 | 2.5 |
| 2 | 5 | knobbly | 1 | 2.7 | 1.9 | **0** | 1.5 | 1.5 | 2.6 |
| 2 | 7.5 | smooth | 0.4 | 2.2 | 1.3 | **14** | 1 | 1.3 | 2.7 |
| 2 | 7.5 | smooth | 1 † | 3.5 | 1.3 | **0** | 1.5 | 1.5 | 2.6 |
| 2 | 7.5 | knobbly | 0.4 | 2.1 | 1.5 | **20** | 1.1 | 1.3 | 3.6 |
| 2 | 7.5 | knobbly | 1 † | 3.5 | 1.5 | **20** | 1.5 | 1.5 | 3.9 |
| 2 | 10 | smooth | 0.4 | 2.1 | 1.1 | **4** | 1.4 | 1.3 | 2.9 |
| 2 | 10 | smooth | 1 † | 4.4 | 1.1 | **0** | 1.5 | 1.5 | 2.9 |
| 2 | 10 | knobbly | 0.4 | 2.0 | 1.1 | **10** | 1.5 | 1.3 | 4.5 |
| 2 | 10 | knobbly | 1 † | 4.4 | 1.1 | **15** | 1.5 | 1.5 | 4.7 |
| 5 (rover) | 12 | smooth | 0.4 | 2.7 | 1.9 | **11** | 2.6 | 3 | 7.2 |
| 5 (rover) | 12 | smooth | 1 † | 5.5 | 1.9 | **0** | 3.7 | 3.7 | 7.2 |
| 5 (rover) | 12 | knobbly | 0.4 | 2.6 | 1.8 | **16** | 2.9 | 3 | 10 |
| 5 (rover) | 12 | knobbly | 1 † | 5.5 | 1.8 | **6** | 3.7 | 3.7 | 11 |

"Pull back" and "forwards" are with wheels that **turn freely** (small drag). If your toy's wheels are hard to turn by hand because of the gears, expect numbers nearer the blocked column.

## The guess "out if the hole is no more than about 1 cm deeper than the track"

The guess is from `WHY_BACK.md` (branch `film/launch`); 1 cm for the rover is 0.17 of a radius. Every try in our runs, sorted by hole minus track:

| hole minus track, in radii | under 0.05 | 0.05 to 0.15 | 0.15 to 0.2 | 0.2 to 0.6 | over 0.6 |
|---|---|---|---|---|---|
| out, all cars | 97 % | 86 % | 49 % | 39 to 51 % | 29 % |
| out, rover only, knobbly | 100 % | 85 to 94 % | 41 % | 38 to 59 % | 24 % |

**The edge is where they said**, but it is not a wall: deeper than that, some still get out. Our "track" is measured behind the car before it spins; the sand thrown back into it is not counted. On the beach, measure both depths and write them down.

## The three assumptions that matter most

1. **All four wheels are driven.** Rear only: 0 of 40.
2. **The sand is a height line with a simple force law**, seen from the side, both sides of the car alike. It does not fall in from the sides, and a wheel pressing on a steep wall does not make it crumble. Spinning holes and pressed holes differ a lot (toy: 35 and 40 of 40).
3. **The belly is 0.4 to 0.7 of a radius above the bottom of the wheels.** With a belly one radius high the 1.2 kg toy got out 40 of 40 instead of 35.

What changed little (1.2 kg toy / rover, out of 40; as in the table: 35 / 33): sand law without the extra drag 36 / 35; spinning throws a quarter as much sand 34 / 37; backwards twice as fast 35 / 35.

## What the sand law was checked against

- **Free wheel:** others measured drag ÷ load of 0.27, 0.43, 0.48 at 0.15, 0.27, 0.37 radii deep (one wheel, 1.2 m, loose sand, read off a figure). The law alone gave about half. **We added one fitted factor (1.9)** and then get 0.27, 0.41, 0.50 for a 7.5 cm wheel. It gives too much for very big wheels.
- **Locked wheel:** others measured drag 0.9 × load and 33 mm sinking; we get 0.7 to 1.1 and 24 to 52 mm.
- Nothing was checked for a wheel backing into its own hole. That is what your test is for.

## What would prove this simulation WRONG

With the 1.2 kg, 7.5 cm, knobbly, four-wheel-drive toy, spun in to 0.4:

1. **3 or fewer of 10** get out. (7 to 10 fits us; 4 to 6: do ten more.)
2. The free pull backwards is **under 0.4 kg or over 1.1 kg** (we say about 0.7).
3. Blocking the wheels does **not** make the pull clearly higher than with free wheels.
4. Spinning alone buries it to the axle while its belly is half a radius high.

Also wrong if a rear-drive car of the same size gets out more often than not. Write down the hole depth, the track depth, the toy's weight and wheels, so that we can run exactly your car.

*Not done:* the wheel and sand numbers of the other session that simulates the rover wheel had not arrived when this was written, so the two may differ.
