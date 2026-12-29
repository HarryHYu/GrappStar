# Why 83 and why 13?

29 December 2026. **Calculated, nothing tested.** A 5 kg rover, wheels in to 0.4 of their radius in dry sand, reverses in its own track. Our guesses: it gets out in 83 of 100 cases. The other set: 13. Why?

## Two honest things first

1. **The 13 is not really the grain simulation's number.** Its maker sent pulls for going **forward** only. We multiplied them with our own guess: going back needs 0.6 to 1.1 of the drag forward. A real simulated pull backwards has been asked for.
2. **Neither set knows how deep the own track is.** That is what decides, see below.

## One number makes the difference: the drag of a freely rolling wheel

Middle values, share of the weight. Back = 0.85 x drag - push of the wheels. Under 0 it drives out by itself.

| Wheels 0.4 deep | Drag, rolling forward | Push of the own wheels | Back |
|---|---|---|---|
| Our guesses, 5 and 10 kg | **0.16** | 0.22 | -0.09 |
| Grain simulation, 5 kg | **0.61** | 0.35 | 0.16 |
| Grain simulation, 10 kg | **0.55** | 0.43 | 0.03 |

Put the drag of the simulation into our guesses, and 83 falls to 1. The better push of its wheels then lifts it to 13. **So it is the drag, not the grip.**

Our 0.16 came from wheels that hardly sink. We let it grow with depth from there, too slowly.

## What others measured

| Source | What | Says |
|---|---|---|
| [Hambleton and Drescher](http://www.jimhambleton.com/uploads/4/8/9/9/4899448/modeling_wheel-induced_rutting_in_soils_rolling.pdf), "Modeling wheel-induced rutting in soils: Rolling", figure 10, with points of Onafeko and Reece. Text read | Free wheel in **loose sand**, 1.2 m across. Read off by us: pull / load **0.27, 0.43, 0.48** at 0.15, 0.27, 0.37 radii deep | **Against our 0.16.** Near the simulation |
| The same, formula 3 | Pull / load = tan(half the contact angle), in their sums hardly dependent on the soil: 0.50 at 0.4 radii, 1.00 at the axle | Between the two sets at the axle (0.65 and 1.43) |
| [Gee-Clough 1979](https://www.sciencedirect.com/science/article/abs/pii/0022489878900022), only seen in a search result and in a review, page refused | Narrow wheels in sand: about the root of depth / diameter, so 0.45 here. Wide wheels more | Near the simulation |
| [Push-pull paper 2015](https://www-robotics.jpl.nasa.gov/media/documents/JoT%20final%20-%20push-pull%20locomotion%20for%20extrication.pdf) | Drag about 0.05 of the weight when the wheels hardly sink; net pull 0.25 to 0.27 | Push of the wheels about 0.3: between the sets |
| [Model tractor](https://library.csbe-scgab.ca/docs/journal/31/31_2_125_ocr.pdf), 290 kg, tilled soil | Second pass in the same rut: 15 % less drag | The only number for a second pass. Not dug in, no sand |

**For a small wheel that drives back in its own rut in dry sand we found no measurement.** Several pages about repeated passes refused to open (an army report, a thesis, a space agency paper). So this gap is a gap in our search too.

## What we think happens: only the extra depth counts

Going **forward** the wheel cuts new sand over its whole depth. Going **back** it has its own track behind it. It must climb only out of the part that is **deeper than the track**.

| Hole deeper than the track by | Pull / load by the formula |
|---|---|
| 0 | small |
| 0.1 radii (6 mm at 5 kg) | 0.23 |
| 0.2 radii (12 mm) | 0.33 |
| 0.4 radii (24 mm) | 0.50 |

With a push of about 0.3 a rover gets out if the hole is no more than about 0.15 to 0.2 radii deeper than its track: **about 1 cm for a 5 kg rover.** That is our guess built on their formula. Their formula was made for forward.

| Drives back out alone, of 100 | Wheels 0.4 deep | 0.6 | 0.8 |
|---|---|---|---|
| Our guesses | 83 | 45 | 16 |
| Simulation x our factor, 5 kg | 13 | 2 | 0 |
| **Third sum:** track 0.1 to 0.3 radii deep, push 0.20 to 0.45 | **47** | 6 | 0 |
| The same with weak or strong wheels | 16 or 87 | 0 or 33 | 0 or 5 |
| Wheels just pressed in, no track | 5 | 0 | 0 |

In the whole chain (light launcher, one throw) the third sum gives about 33 of 100, between 25 and 42. The two old numbers are 44 and 27.

## Which is more likely right for a 5 kg rover? Our honest odds

| Question | Our guesses | Simulation |
|---|---|---|
| Drag **forward**, 0.4 deep: whose number is nearer? | 10 % | **90 %** |
| Drives **back** out alone, 0.4 deep: nearer to 83 or to 13? | 45 % | 55 % |
| Whole chain: nearer to 44 or to 27? | 35 % | **65 %** |

These odds are judgement, not a sum. **Backwards is close to a coin toss. Forward we were most likely wrong.** We keep both sets on all pages until there is a measurement.

## Does the simulation rest on one wheel and one depth?

- **Depth:** for 5 kg only two depths, 30 mm and the axle. The 13 stands on the 30 mm case.
- **Wheel:** we read its numbers as one wheel of 75 mm radius for all rovers. Width, ribs, size of the grains, how the hole was made and how many runs: **asked, not known to us yet.**
- The measured points above come from one wheel of 1.2 m. A small wheel on real sand grains can differ.

## What it changes in the test

**Measure two depths, not one:** how deep the wheel stands, and how deep the track right behind it is. The difference should decide. If the car gets out up to about 1 cm difference and not beyond, the third sum is right.

Program: `why_back.py`, all numbers: `why_back.txt`.
