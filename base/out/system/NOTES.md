# GrappStar system sim: notes

Page: `base/out/system/sim.html`, built by `python -m tools.system_sim --shots` (from `base/`; the D51 build is forced). Built 2026-12-23 00:23 from base/cad/parts and spec/params.py at 2788d94 with uncommitted changes in base/cad/parts/launch_dart_v37_solid.npz, base/cad/parts/steps_d54.py, base/cad/parts/winch.py, base/spec/BASE_PROGRESS.md, base/spec/D51.md, base/spec/DECISIONS.md, base/spec/params.py (the base was being made more compact while this ran), kedge/out37 and the D51 landing pick in base/out/system/landing (tools/system_landing.py; render/motion/motion.json only for the carriage stroke shape). Rerun `python -m tools.system_landing --node-path <rapier dir>` when the launch or the dart changes, then `python -m tools.system_sim --shots`: every number below is recomputed.

**The page and these notes can differ.** While the landing here was found with older, stronger springs, the page shows the mission with today's springs (tools/mission_page_springs.py, called at the end of this program). The numbers below belong to the older landing until tools/system_landing.py has found a new one.

## How the page is put together

- Base: the D51 Assembly (frame, drum, launch, winch) for parts, meshes, joints and kin(); the mission order and state keys from the D51 TIMELINE, driven at real-time motor speeds (wiper 45 rpm no load, 15 N m stall; the D52 winch drum 1.5 x wiper, the collar in or out in 29.3 wiper deg, the sleeve's 36 deg of play; line counted on the drum pack radius). The rover is not modelled: during the tow the whole base slides along x.
- Dart: kedge/out37 parts and meshes; leg, pods, deploy axle and augers posed with the parts.json joints (world = T(pos) RotY(sgn deg) local).
- Dart motion: the shot on the D51 carriage (stroke time from base/physics d51, the D50 carriage trace shape), the slide out of the cradle, then the D51 flight and the v37 righting / anchoring / tow sim of the representative run from tools/system_landing.py (base/out/system/landing: the flight rows and the per-step sim trace, committed so the page rebuilds without node). Release, reel-in and the approach into the carriage are kinematic (no sim).
- Line: winch.line_head at the top of the drum, straight along the line axis to the pusher hole, over the lip roller when the dart is ahead and below (the launch line rule), and render/motion/rope.py for the free line from the end of the stroke until it is taut in the tow (the drag pad's payout drag).

## Where the base and the dart data disagree

1. **Range.** The page now flies the real D51 launch: 8.152 m/s (params LAUNCH.flight 8.16), 34 deg, 0.42 N drum drag as the payout drag, from the D51 seat (tools/system_landing.py: render/motion's Flight3D, then the kedge v37 righting sim from the flight's end state). Nose impact **5.99 m** from the ground point under the rail pivot, rest and anchor at **6.31 m** (tail knot 6.14 m); over the nominal batch the rest point spans 5.93 to 6.44 m (median 6.20). The base's point-mass physics says **5.95 m**: the dart model lands 6.00 m without tip-off and wind (+1 percent), 6.32 m at 0.25 N, and the dart then rolls 0.32 m on, which the base never counts. The old render/motion pick (D50 rail, 6.824 m/s, 0.25 N) landed at 4.61 m: no longer used.
2. **Launch speed and stroke.** Agree now: the page uses the params muzzle speed and the base physics stroke (0.0500 s for the three springs; the D50 carriage trace shape is scaled to it). render/motion's pick used 6.824 m/s (base/physics launcher.py with its 279 g default dart and the D50 two springs).
3. **Seat and separation.** The search launched from the D51 seat itself, so the slide out of the cradle ends 0.00 mm from the flight's start. The dart slides without rotation while its tail is in the cradle (the render model rotated it there, which dipped the pods 0.6 mm into the stop frames) and the 3.5 deg tip-off attitude comes in over the first 0.15 s of flight. The dart on the cradle: tail exactly on the pusher face (u 70.6 vs 70.6), axis at w 84.6 (the base rests it 0.4 low), no overlap with any base part, also passing under the D51i centre spring bridge (check below).
4. **Flight time and apex.** Base physics 0.97 s, apex 1.46 m; the dart model 0.97 s from the lip roller, CG apex 1.40 m above the ground, impact -44 deg nose down (nominal batch -51 to -38).
5. **The righting leg is rarely needed at the D51 launch.** In 40 D51 launches with render/motion's disturbances (tip-off up to 1 rad/s and 5 deg, yaw alike, cross-wind 1.5 m/s) the dart never lands inverted: legFlip 6, none 1, podRoll 33, 6 used the leg, largest tilt after landing 179 deg; 40 of 40 righted, planted both drills and held 40, 45, 50 N; rest 5.93 to 6.44 m. At the D50 launch 91 of 160 needed the leg. The faster, flatter D51 shot hits nose down and the dart falls onto a flank, which a pod roll fixes. The page flies the representative run (commonest righting, rest nearest the median: run 26).
6. **Line out.** TIMELINE: 4.6 m after the flight, tow to 1.6 m, reel-in to 0.4 m. Here: 5.91 m at the impact, 6.18 m once the dart is at rest, 2.29 m at the tow cap (the dart 2.0 m off the lip roller; line out counts from the load state and includes the 0.25 m from the pusher to the roller once the dart is off the carriage). The spool holds 12 m. The page reads the TIMELINE's tow and reel-in lengths as distances from the lip roller.
7. **The tow moves the rover.** The TIMELINE winds 3.0 m in the tow with the base fixed and the dart anchored, which only works if the rover moves: here it winches itself 3.90 m toward the anchor at the 40 N tow limit (the rover at 0.156 m/s). That is a stuck rover dragged at the limit; the firmware TOW state stops when the tension reaches max_n, so a free-rolling rover ends the tow by the cap with the tension below the limit. The tow pitch is simulated with the line from the D51 lip roller top (0.40 m up): at the start of the tow (4 deg down to the tail) the dart pitches 8.3 deg nose up at 40 N; rerun with the roller at the 2.0 m cap (line 12 deg) it pitches 8.0 deg and the anchors let go at 46.4 N (at the start 54.1 N): the steeper line costs about 7.7 N of holding, still above the 40 N limit (sim_pick_d51_cap.json). The page shows the start-of-tow pitch through the whole tow. The D51 tow cap is 2.0 m at 40 N now (three springs hold the carriage on its stop).
8. **Cock slack: resolved by the interleaved cock.** The TIMELINE now cocks in 48 forward steps with a take-up after each (1275 deg forward, 1082 deg backward, 45.6 s here): the slack between the eye and the pusher peaks at 10 mm (params cock_steps max_slack_mm 9.7), counted here from the carriage draw less the line wound once the pin is out. The fire run draws the last 8 mm after the final take-up (D51.md short-cock note). The small loop is drawn hanging free and the check below finds no base part in its way. The previous one-shot cock left 224 mm of slack that had nowhere to go.
9. **Durations.** The TIMELINE is schematic; real time here: fire 0.6 s -> 1.5 s, anchor 4.0 s -> 10.8 s, tow 6.0 s -> 27.2 s, release 2.0 s -> 13.9 s, reel_in 3.0 s -> 8.4 s, approach 4.0 s -> 17.9 s; the cock and take-up 45.6 s (TIMELINE step durations). The dart's own landing, righting and anchoring take 14.5 s.
10. **Reel-in end.** D51.md section 6 ends REEL_IN at about 1.5 m of line and runs APPROACH (30 percent) from there; the TIMELINE reels in at full duty to 0.4 m. The page follows the TIMELINE.
11. **The dart rests off the line axis** by 58 mm to the right (cross-wind -1.06 m/s); the base assumes the dart on the axis. Harmless for the line over the lip roller groove.
12. **Agree:** the tail knot (parts.json (163.5, 1.5, -3.0)): eye, pusher hole and knot collinear within 0.1 mm; dart mass and CG (the landing sim's job is written from the final CAD), folded envelope, the tail tie, the launch speed and stroke (item 2).
13. **Sim contact.** The sim's soft contact lets the dart dip 0.6 mm into the ground in the bounce and about 0.2 mm at rest (render/motion README).

## Checks

Dart (folded surface points) and line (eye to knot) against every posed base mesh; depth inside a part in mm (over 0.3 counts; the line may touch the reel cover at the eye and the lip roller groove).

| state | t (s) | dart inside | line inside |
|---|---|---|---|
| load | 1.0 | none | none |
| cock step, slack 10 mm | 3.28 | none | none |
| cock step, slack 10 mm | 5.16 | none | none |
| cock step, slack 10 mm | 7.08 | none | none |
| cock step, slack 10 mm | 8.96 | none | none |
| cock step, slack 10 mm | 10.88 | none | none |
| cock step, slack 10 mm | 12.76 | none | none |
| cock step, slack 10 mm | 14.68 | none | none |
| cock step, slack 10 mm | 16.56 | none | none |
| cock step, slack 10 mm | 18.48 | none | none |
| cock step, slack 10 mm | 20.36 | none | none |
| cock step, slack 10 mm | 22.28 | none | none |
| cock step, slack 10 mm | 24.16 | none | none |
| cock step, slack 10 mm | 26.08 | none | none |
| cock step, slack 10 mm | 27.96 | none | none |
| cock step, slack 10 mm | 29.88 | none | none |
| cock step, slack 10 mm | 31.76 | none | none |
| cock step, slack 10 mm | 33.68 | none | none |
| cock step, slack 10 mm | 35.56 | none | none |
| cock step, slack 10 mm | 37.48 | none | none |
| cock step, slack 10 mm | 39.36 | none | none |
| cock step, slack 10 mm | 41.28 | none | none |
| cock step, slack 10 mm | 43.16 | none | none |
| cock step, slack 10 mm | 45.08 | none | none |
| cock step, slack 9 mm | 46.96 | none | none |
| cock step, slack 8 mm | 48.47 | none | none |
| cock step, slack 8 mm | 49.02 | none | none |
| cock step, slack 10 mm | 136.5 | none | none |
| cock step, slack 10 mm | 138.4 | none | none |
| cock step, slack 10 mm | 140.3 | none | none |
| cock step, slack 10 mm | 142.2 | none | none |
| cock step, slack 10 mm | 144.1 | none | none |
| cock step, slack 10 mm | 146.0 | none | none |
| cock step, slack 10 mm | 147.9 | none | none |
| cock step, slack 10 mm | 149.8 | none | none |
| cock step, slack 10 mm | 151.7 | none | none |
| cock step, slack 10 mm | 153.6 | none | none |
| cock step, slack 10 mm | 155.5 | none | none |
| cock step, slack 10 mm | 157.4 | none | none |
| cock step, slack 10 mm | 159.3 | none | none |
| cock step, slack 10 mm | 161.2 | none | none |
| cock step, slack 10 mm | 163.1 | none | none |
| cock step, slack 10 mm | 165.0 | none | none |
| cock step, slack 10 mm | 166.9 | none | none |
| cock step, slack 10 mm | 168.8 | none | none |
| cock step, slack 10 mm | 170.7 | none | none |
| cock step, slack 10 mm | 172.6 | none | none |
| cock step, slack 10 mm | 174.5 | none | none |
| cock step, slack 10 mm | 176.4 | none | none |
| cock step, slack 10 mm | 178.3 | none | none |
| cock step, slack 9 mm | 180.2 | none | none |
| take-up end | 47.6 | none | none |
| release | 49.613 | none | none |
| stroke half | 49.633 | none | none |
| slide / exit 0 ms | 49.663 | none | none |
| slide / exit 10 ms | 49.673 | none | none |
| slide / exit 20 ms | 49.683 | none | launch_carriage_yoke 2.46 |
| slide / exit 30 ms | 49.693 | none | launch_carriage 2.65 |
| slide / exit 41 ms | 49.703 | none | none |
| slide / exit 51 ms | 49.713 | none | launch_carriage 2.92, launch_carriage_yoke 0.71 |
| slide / exit 61 ms | 49.723 | none | none |
| slide / exit 71 ms | 49.734 | none | none |
| slide / exit 81 ms | 49.743 | none | none |
| approach 0.00 | 116.285 | none | none |
| approach 0.05 | 117.2 | none | none |
| approach 0.10 | 118.1 | none | none |
| approach 0.15 | 119.0 | none | none |
| approach 0.20 | 119.85 | none | none |
| approach 0.25 | 120.75 | none | none |
| approach 0.30 | 121.65 | none | none |
| approach 0.35 | 122.55 | none | none |
| approach 0.40 | 123.45 | none | none |
| approach 0.45 | 124.35 | none | none |
| approach 0.50 | 125.25 | none | none |
| approach 0.55 | 126.15 | none | none |
| approach 0.60 | 127.05 | none | none |
| approach 0.65 | 127.95 | none | none |
| approach 0.70 | 128.85 | none | none |
| approach 0.75 | 129.75 | none | none |
| approach 0.80 | 130.65 | none | none |
| approach 0.85 | 131.55 | none | none |
| approach 0.90 | 132.45 | none | none |
| approach 0.95 | 133.35 | none | none |
| approach 1.00 | 134.233 | none | none |
| seated | 134.45 | none | none |
| re-cocked | 180.833 | none | none |

Lowest point of the dart above the ground (mm) while it lies on it: righting -0.21 to 0.04; anchor -0.2 to -0.14; release -0.2 to 0.23; reel_in 0.04 to 0.04.

## Approximations

- The approach is kinematic: the tail lifts once it is 0.3 m from the lip roller, the dart hangs from the line under the roller, its body rolls over the roller (hull tangent to it) and it tips into the cradle; no sim, no friction.
- Release: the drills screw out while the pods fold back to 13 deg at the anchor's rate, then the pods fold at the worm's free speed; the nose comes down as the anchors let go.
- The pods and leg come from the sim's joint angles; the augers spin at 45 rpm while the sim drills (render/motion).
- The cock slack is drawn as a free hanging catenary (see 8).
