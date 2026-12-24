# Which way do the drills and the reel turn, in every film and 3D page?

Looked through on 24 December 2026. Result: **no film is wrong, so none has to be made again.** Two 3D pages were wrong and were repaired the same morning.
All of this is about pictures. No drill and no reel has been turned in real soil or under a real load.

## How to see it in a film

A drill goes in when its thread wanders from the tip towards the motor. It comes out when the thread wanders towards the tip.
Take 6 to 8 pictures in a row and follow one crest of the thread. This works from every side and for both threads.
The left drill has a left-hand thread and the right drill a right-hand one, so they are mirror images and turn against each other.

For the reel: the line must go onto the drum on the side that moves away from the launcher's muzzle. When the dart is thrown, that same spot must run out with the line.

## Films

Picture numbers count from 0, 24 a second.

| File | Right or wrong | How seen |
|---|---|---|
| `film/e_drills2.mp4` | right | pictures 46 to 58: the thread of the near drill goes from tip to motor. The far drill is hidden |
| `film/p_drill_cut.mp4` | right | pictures 84 to 96: the thread moves towards the motor, about the same step each time |
| `film/r_two_grounds.mp4` | right | dug bed 64 to 76, lawn 68 to 80: towards the motor in both halves |
| `film/k_glass.mp4` | right | pictures 112 to 120 one drill, 128 to 140 the other: both towards the motor, threads are mirror images, so they turn against each other |
| `film/g_home3.mp4` | right | pictures 37 to 50: here the drill comes OUT, and the thread goes towards the tip as it must. The reel cannot be seen; its turning is right in the numbers |
| `film/m_glass_launcher.mp4` | right | pictures 166 to 173: the line runs onto the top of the drum. Which way the drum turns is from the program (winding in is minus, as on the 3D pages): it turns too far from picture to picture to follow by eye. The drills stand still |
| `film/f_pull2.mp4` | right to the eye | the drills are in the soil and the reel is hidden. See the note below |
| `film/a_draw2`, `b_shot2`, `c_flight2`, `d_righting2` | nothing to be wrong | the drills stand still: by the numbers they turn only while drilling in, at the first pull and while coming out |
| `film/h_build_dart2`, `i_build_launcher2`, `j_gears`, `loop_dart`, `loop_dart_small`, `turn_dart`, `turn_launcher` | nothing to be wrong | the drills do not turn, or there are none |
| `film/o_scoop_cut`, `q_garden_round` | nothing to be wrong | no drill in it |
| `film/cut15.mp4`, `film/cut60.mp4` | right | pictures compared: they hold the corrected drill film, forwards |
| `docs/report/rough_cut/rough_cut_4_minutes.mp4`, `rough_cut_55_seconds.mp4` | right | 8 pictures in a row compared with `e_drills2` and `k_glass`: the same ones, in the same order |
| `site/media/films/*.mp4` (also `head-proof` and `cut60`) | right | compared with the films above: the same pictures, in the same order |

A film of the first drop does not exist. `first_drop.jpg` is a single picture.

**Note on `f_pull2`:** it was made before the numbers were put right on 24 December. At the first pull both drills turn by 17 degrees, in that film the wrong way round. They are under the soil then, so nobody can see it. No line has to be changed: `_thread()` in `mission.py` puts it right the next time the film is made.

## 3D pages

| File | Right or wrong | How seen |
|---|---|---|
| Website, moving scene (`site/app/scene.js`, from `site_sources/scene`) | right | opened in a browser, 8 pictures 45 degrees apart: the thread goes towards the motor. Both drills by the numbers: 7.4 turns in, 8.4 out, against each other |
| Website, launcher with buttons (`site/js/mech.js`) | right | read in the program: the line leaves over the top of the drum, the top runs with it when thrown and back when winding |
| Build it in 3D (`base/print_sets/BUILD_IN_3D.html`) | right | nothing turns, parts slide in. Each drill has its own thread, none is mirrored |
| Whole mission (`base/out/system/sim.html`) | drills were **wrong**, repaired | both drills turned out of the ground while going in. Reel right: 986 of 988 moments |
| Dart viewer (`kedge/viewer.html`, `kedge/pub*/index.html`) | was **wrong** for versions 35 to 39, repaired | it knew only the threads of the older darts |
| Launcher (`base/out/d51/sim.html`) and the pages about reel, collar and whole chain (`base/out/explainer`) | right | `check_reel.py`: the line leaves the drum on the side that the turning says |
| Practice page (`docs/learn/practice`) | nothing to be wrong | flat drawings, no drill turns |
| Old mission pages of dart 30 (`kedge/gs`, `kedge/pack_gs`, `kedge/site`) | not wrong, but still | the drills do not turn there at all |
| Old packs (`kedge/dist_v35` to `dist_v37`) | **wrong**, left so on purpose | archive, it stays as it was |
| Old launcher (`base/out/base/sim.html`), first sketches (`originals`) | not checked | the reel of a launcher that is not built any more |

## So that it stays right

`python3 -m pytest -q docs/media/src/test_drill_hand.py` looks at the thread in the drawing, the numbers behind the films, the website, the 3D pages and the reel.
It cannot look into a finished film. After making a film with a turning drill, follow a crest by eye as described above.
