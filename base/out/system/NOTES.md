# GrappStar system sim: notes

Page: `base/out/system/sim.html`, built by `python -m tools.system_sim --shots` (from `base/`; the D51 build is forced). Built 2026-12-08 21:55 from base/cad/parts and spec/params.py at a813bdb with uncommitted changes in base/cad/parts/drum.py, base/cad/parts/frame.py, base/cad/parts/launch.py, base/cad/parts/launch_stop.py, base/cad/parts/spincast.py, base/spec/params.py (the base was being made more compact while this ran), kedge/out35, render/motion/motion.json and render/motion/sim/sim_pick_out35.json. Rerun after any base or dart change: every number below is recomputed.

## How the page is put together

- Base: the D51 Assembly (frame, drum, launch, spincast) for parts, meshes, joints and kin(); the mission order and state keys from the D51 TIMELINE, driven at real-time motor speeds (wiper 45 rpm no load, 15 N m stall; rotor 1.25 x wiper; line counted on the spool pack radius). The rover is not modelled: during the tow the whole base slides along x.
- Dart: kedge/out35 parts and meshes; leg, pods, deploy axle and augers posed with the parts.json joints (world = T(pos) RotY(sgn deg) local).
- Dart motion: the shot on the D51 carriage (the D50 carriage stroke trace from motion.json, same springs and release table: 0.0600 s), then the motion.json flight blended from the D51 seat into the physics path before the impact, then the v35 sim trace (bounce, righting by the leg, pods, drills, the tow pitching the nose up). Release, reel-in and the approach into the carriage are kinematic (no sim).
- Line: spincast.line_head inside the reel, straight along the line axis from the eye to the pusher hole, over the lip roller when the dart is ahead and below (the launch line rule), and render/motion/rope.py for the free line from the end of the stroke until it is taut in the tow (0.8 N peel, no overrun: the spool does not turn).

## Where the base and the dart data disagree

1. **Range.** Base D51 physics (point mass, 34 deg, 7.56 m/s, 0.8 N peel): **4.31 m** from the ground point under the rail pivot. The dart physics this page flies (render/motion pick: 6.824 m/s, 33.26 deg, 0.25 N payout drag, kedge/flight34 strip aero, tip-off): nose impact **4.66 m**, and after the bounce and roll it rests and anchors at **5.47 m** (tail knot 5.32 m). The same dart model fed the D51 launch (7.56 m/s, 0.8 N peel, 34 deg) also lands at 4.65 m (4.66 m without tip-off and wind; 5.59 m at 0.25 N): the faster D51 shot and its larger peel cancel in the dart model, so the gap to 4.31 m is the two flight models (point mass vs strip aero), about 8 percent, plus a 0.81 m roll the base never counts.
2. **Launch speed.** D51 7.56 m/s (base/physics d51.py, v35 249.6 g, 12.1 J) vs the dart pick 6.824 m/s (dart_model.launch_trace: base/physics launcher.py with its 279 g default dart, D50).
3. **Rail angle and seat.** D51 is fixed at 34 deg; the flight data left the D50 rail at 33.26 deg. At the end of the stroke the D51 seat and the D50 flight differ by 10.9 mm and 0.93 deg (blended out over the flight). The dart on the D51 cradle: tail exactly on the pusher face (u 78.6 vs 78.6), axis at w 84.6 (the base rests it 0.4 low), no overlap with any base part (check below).
4. **Flight time and apex.** D51 physics 0.86 s, apex 1.24 m; the flown pick 0.84 s, CG apex 1.12 m; the dart model with the D51 launch 0.90 s, 1.24 m. Impact attitude -68 deg nose down (pick) vs -60 deg (D51 launch): the bounce and the rest point would change; the righting sim only exists for the pick.
5. **Line out.** TIMELINE: 4.6 m after the flight, tow to 1.6 m, reel-in to 0.4 m. Here: 4.63 m at the impact (agrees), 5.42 m once the dart has rolled to rest, 1.93 m at the tow cap (the dart 1.6 m off the lip roller; line out counts from the load state and includes the 0.28 m from the pusher to the roller once the dart is off the carriage). The page reads the TIMELINE's 1.6 m and 0.4 m as distances from the lip roller.
6. **The tow moves the rover.** The TIMELINE winds 3.0 m in the tow with the base fixed and the dart anchored, which only works if the rover moves: here it winches itself 3.44 m toward the anchor at the 40 N tow limit (40 s in all, the rover at 0.093 m/s). That is a stuck rover dragged at the limit; the firmware TOW state stops when the tension reaches max_n, so a free-rolling rover ends the tow by the cap with the tension below the limit. The sim's tow pulled toward a D50 reel point 0.27 m up, about 3 deg down to the tail; the D51 lip roller is 0.42 m up, so the line comes down at 5 deg at the start of the tow and 14 deg at the 1.6 m cap. The steeper pull on the tail is not simulated (the sim pitched the dart 11.2 deg nose up at 40 N; the page holds that).
7. **Take-up.** The cock leaves 224 mm of line slack (the pusher moves 224 mm toward the eye): 492 wiper deg with the spool in params now (pack r 20.9 mm), vs 300 in the TIMELINE and '0.26 m = 1.3 wiper turns' in D51.md.
8. **The cock slack has no room.** Those 224 mm of line lie in the 52 mm between the eye and the cocked pusher. Drawn hanging free (as here) it passes through the rail rear, the yoke, the reel frame and the e-bay (check below); D51.md's short-cock note only covers 20 to 45 mm. Where the full slack goes (and that it never snags the yoke) is open.
9. **Durations.** The TIMELINE is schematic; real time here: cock 4.0 s -> 2.1 s, take_up 3.0 s -> 6.3 s, fire 0.6 s -> 0.3 s, anchor 4.0 s -> 11.6 s, tow 6.0 s -> 39.8 s, release 2.0 s -> 12.2 s, reel_in 3.0 s -> 10.5 s, approach 4.0 s -> 30.9 s. The dart's own landing, righting and anchoring take 17.9 s.
10. **Reel-in end.** D51.md section 6 ends REEL_IN at about 1.5 m of line and runs APPROACH (30 percent) from there; the TIMELINE reels in at full duty to 0.4 m. The page follows the TIMELINE.
11. **The dart rests off the line axis** by 48 mm (the pick's 0.5 m/s cross-wind); the base assumes the dart on the axis. Harmless for the line over the lip roller groove.
12. **Agree:** the tail knot (v35 parts.json (154.2, 3.5, -2.4) and the base's tie() both put it at rail (76.4, -3.5, 82.2): eye, pusher hole and knot collinear within 0.0 mm), dart mass 249.6 g, folded envelope, the tail tie.
13. **Sim contact.** The sim's soft contact lets the dart dip 2.6 mm into the ground in the bounce and about 0.2 mm at rest (render/motion README).

## Checks

Dart (folded surface points) and line (eye to knot) against every posed base mesh; depth inside a part in mm (over 0.3 counts; the line may touch the reel cover at the eye and the lip roller groove).

| state | t (s) | dart inside | line inside |
|---|---|---|---|
| load | 1.0 | none | none |
| cocked | 4.2 | none | frame_ebay 1.23, frame_ebay_lid 1.85, launch_rail_rear 5.25, launch_carriage_yoke 2.98, spincast_frame 3.61 |
| take-up end | 10.652 | none | none |
| release | 11.483 | none | none |
| stroke half | 11.513 | none | none |
| leaves the cradle | 11.565 | none | none |
| approach 0.00 | 94.464 | none | none |
| approach 0.05 | 96.0 | none | none |
| approach 0.10 | 97.55 | none | none |
| approach 0.15 | 99.1 | none | none |
| approach 0.20 | 100.65 | none | none |
| approach 0.25 | 102.2 | none | none |
| approach 0.30 | 103.75 | none | none |
| approach 0.35 | 105.3 | none | none |
| approach 0.40 | 106.8 | none | none |
| approach 0.45 | 108.35 | none | none |
| approach 0.50 | 109.9 | none | none |
| approach 0.55 | 111.45 | none | none |
| approach 0.60 | 113.0 | none | none |
| approach 0.65 | 114.55 | none | none |
| approach 0.70 | 116.1 | none | none |
| approach 0.75 | 117.65 | none | none |
| approach 0.80 | 119.2 | none | none |
| approach 0.85 | 120.7 | none | none |
| approach 0.90 | 122.25 | none | none |
| approach 0.95 | 123.8 | none | none |
| approach 1.00 | 125.354 | none | none |
| seated | 125.55 | none | none |
| re-cocked | 128.44 | none | frame_ebay 1.24, frame_ebay_lid 1.84, launch_rail_rear 5.21, launch_carriage_yoke 2.94, spincast_frame 3.68 |

Lowest point of the dart above the ground (mm) while it lies on it: righting -1.43 to 1.81; anchor -0.21 to -0.16; release -0.36 to -0.0; reel_in 0.0 to 0.0.

## Approximations

- The approach is kinematic: the tail lifts once it is 0.3 m from the lip roller, the dart hangs from the line under the roller, its body rolls over the roller (hull tangent to it) and it tips into the cradle; no sim, no friction.
- Release: the drills screw out while the pods fold back to 13 deg at the anchor's rate, then the pods fold at the worm's free speed; the nose comes down as the anchors let go.
- The pods and leg come from the sim's joint angles; the augers spin at 45 rpm while the sim drills (render/motion).
- The cock slack is drawn as a free hanging catenary (see 8).
