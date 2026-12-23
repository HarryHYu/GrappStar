# A hook that goes on from 2 m away

24 December 2026. **Everything is calculated or measured in the drawing. Nothing has been printed, pulled or tried.** Page for the test: [ROPE_HOOK.pdf](ROPE_HOOK.pdf). Print file: `rope_hook_PLA.3mf`. Sums: [sums.txt](sums.txt).

![Bar on the test cart, hook on a stick](img/cart.jpg)

![From the side](img/steps.png)

## The idea

- **The bar is wide, not the hook.** A mouth 11 cm wide on the hook would reach about 7 cm past the bar, into the wheels. So the rover carries a flat U with 136 mm of free width, and the hook is only 14 mm wide.
- **The hook has no moving parts.** Its nose is a ramp. It climbs the bar, a springy arm lets the head rise, and the head drops behind the bar.
- **It stays when the pull changes** because the tooth leans 10 degrees over the bar and reaches 15 mm down behind it. Pushing it further only brings the back wall of the hook against the bar.
- **It lets go only when the rope is loose:** lift it about 2 cm, then back. A person does that with the stick. For a second rover there is a hole for a thin string in the nose, and a small motor would have to pull that string up. **That motor part is not drawn.** So a second rover can hook on by itself, but not let go by itself.

## Numbers

| | |
|---|---|
| Print, Bambu Studio 2.9.2, PLA, layers 0.28 mm, 4 walls, 100 % full | **1 h 55, 74 g**, no supports, no warnings, both parts on one plate |
| Bar | 96 x 158 x 9 mm, 46 g. Lies flat. 2 screws M3 x 8 on the test cart (up to 4 on a flat plate not thicker than 3 mm), or string round a square tube. No inserts |
| Hook | 253 mm long, 14 mm wide, 29 g. Printed on its side with a brim |
| Catches | 5 cm to the side **and** 10 degrees askew, played through in the shapes on the test cart. Straight: 6 cm. At 6.5 cm it misses |
| Height | from 16 mm too low to 6 mm too high. So aim 5 mm low. **This is the tight one** |
| Push needed | 2 to 6 N (friction 0.3 GUESSED). The arm buckles at about 12 N |
| Pull of 150 N | weakest place: the bar with the rope 20 degrees up, factor 2.3. Across the layers (hook askew): factor 5.9. The other rows are in `sums.txt` |
| Breaks at | about 34 kg (20 to 60, GUESSED range). Not to be tried: the test stops at 15 kg |

PLA is taken as 50 MPa along and 15 across the layers. Both are guesses.

**Height above the ground.** On the test cart the bar is 64 mm high, because it lies on the deck. A 3 kg cart then tips at 45 N, so the test stops at 4 kg. Under the edge of a flat rover (54 mm) it is 53 N, at 40 mm it would be 72 N. **15 kg is what the plastic should hold, not what a small rover can take.**

## What we expect

| Ten tries | Hits |
|---|---|
| Person, stick 2 m | 8 (5 to 9) |
| Hook slid along the floor, up to 5 cm off and 10 degrees askew | 8 of 8 |
| The same, 7 cm off | 0 of 2 |

The first line comes from guessed errors of the hand (25 mm sideways, 5 degrees, 9 mm in height). Most misses should come from the **height**.

## What is weak

- **Dug in to the axles, the bar is nearly in the sand.** Then the nose digs instead of climbing. A person can clear it with the stick, a rover can not. This could spoil the idea just when it is needed.
- **A second rover needs grip.** If the stuck one can still turn its wheels, an equal rover on firm ground may do. If not, it must be 2 to 6 times as heavy ([sums](../who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md)). The hook does not change that.
- The bar stands 6.6 cm in front of the rover and can bump into things.
- The way in was checked without friction to the side and without the arm bending sideways.
- PLA creeps and gets soft in a hot car. Do not leave it under pull.

## What others do, and what is for sale

- **Simplest and nearly free: a loop of rope tied to the rover before it drives, and a bent wire or a broom with a screw hook.** For a person who stands there this does nearly the same. The printed pair is only better if the hook must find the bar without fine aiming.
- **Boat hooks that thread a rope through a ring from a distance** exist. One is 2.5 m long and was [US$219.95, now marked as discontinued](https://www.landfallnavigation.com/hook-n-moor.html). Another shop has [shorter ones from US$231.91](https://fisheriessupply.com/new-england-rope-hook-and-moor-telescoping-boat-mooring-hook). Neither page gives a load. They need a hand at the other end, so they are no use on a rover.
- **A university team** let one rover tow another with a claw on an arm with two motors, because their rovers could not aim well enough without it. They needed to know the place to [about 5 cm](https://mrsd.ri.cmu.edu/wp-content/uploads/2018/08/TeamI_FinalReport.pdf) (pages 6 to 8). That is the same size of error as here.
- **A space agency** had a robot arm hang the eye of a tether on [a hook on the second rover](https://elib.dlr.de/204330/1/20240517_paper_winch_experiment_ELIB_copyright.pdf). It worked on a volcano. The eye was made as big as the arm's error.
- **So neither the tow hook nor the self-aiming idea is new.** We did not find this wide bar with a snap hook for a small rover for sale. We looked only a little, so that proves nothing.

## Files

`parts.py` draws both parts with the project's own Python shapes (manifold3d, as the launcher; not build123d), checks them on the real test cart (nothing overlaps, screw heads are free), plays the hooking through, does the sums, slices and makes the pictures. `sheet.py` makes the page.
