# GrappStar system sim: notes

Page: `base/out/system/sim.html`, built by `python -m tools.system_sim --shots` (from `base/`; the D51 build is forced). Built 2026-12-08 23:33 from base/cad/parts and spec/params.py at aa72123 with uncommitted changes in base/cad/parts/drum.py, base/cad/parts/frame.py, base/cad/parts/launch.py, base/cad/parts/launch_stop.py, base/cad/parts/spincast.py, base/spec/BASE_SPEC.md, base/spec/D51.md, base/spec/DECISIONS.md, base/spec/params.py (the base was being made more compact while this ran), kedge/out35 and the D51 landing pick in base/out/system/landing (tools/system_landing.py; render/motion/motion.json only for the carriage stroke shape). Rerun `python -m tools.system_landing --node-path <rapier dir>` when the launch or the dart changes, then `python -m tools.system_sim --shots`: every number below is recomputed.

## How the page is put together

- Base: the D51 Assembly (frame, drum, launch, spincast) for parts, meshes, joints and kin(); the mission order and state keys from the D51 TIMELINE, driven at real-time motor speeds (wiper 45 rpm no load, 15 N m stall; rotor 1.25 x wiper; line counted on the spool pack radius). The rover is not modelled: during the tow the whole base slides along x.
- Dart: kedge/out35 parts and meshes; leg, pods, deploy axle and augers posed with the parts.json joints (world = T(pos) RotY(sgn deg) local).
- Dart motion: the shot on the D51 carriage (stroke time from base/physics d51, the D50 carriage trace shape), the slide out of the cradle, then the D51 flight and the v35 righting / anchoring / tow sim of the representative run from tools/system_landing.py (base/out/system/landing: the flight rows and the per-step sim trace, committed so the page rebuilds without node). Release, reel-in and the approach into the carriage are kinematic (no sim).
- Line: spincast.line_head inside the reel, straight along the line axis from the eye to the pusher hole, over the lip roller when the dart is ahead and below (the launch line rule), and render/motion/rope.py for the free line from the end of the stroke until it is taut in the tow (0.8 N peel, no overrun: the spool does not turn).

## Where the base and the dart data disagree

1. **Range.** The page now flies the real D51 launch: 9.422 m/s (params LAUNCH.flight 9.41), 34 deg, 0.8 N spincast peel as the payout drag, from the D51 seat (tools/system_landing.py: render/motion's Flight3D, then the kedge v35 righting sim from the flight's end state). Nose impact **6.82 m** from the ground point under the rail pivot, rest and anchor at **7.15 m** (tail knot 7.00 m); over the nominal batch the rest point spans 6.76 to 7.05 m (median 6.91). The base's point-mass physics says **6.38 m**: the dart model lands 6.83 m without tip-off and wind (+7 percent), 8.19 m at 0.25 N, and the dart then rolls 0.33 m on, which the base never counts. The old render/motion pick (D50 rail, 6.824 m/s, 0.25 N) landed at 4.66 m: no longer used.
2. **Launch speed and stroke.** Agree now: the page uses the params muzzle speed and the base physics stroke (0.0440 s for the three springs; the D50 carriage trace shape is scaled to it). render/motion's pick used 6.824 m/s (base/physics launcher.py with its 279 g default dart and the D50 two springs).
3. **Seat and separation.** The search launched from the D51 seat itself, so the slide out of the cradle ends 0.00 mm from the flight's start. The dart slides without rotation while its tail is in the cradle (the render model rotated it there, which dipped the pods 0.6 mm into the stop frames) and the 11.9 deg tip-off attitude comes in over the first 0.15 s of flight. The dart on the cradle: tail exactly on the pusher face (u 78.6 vs 78.6), axis at w 84.6 (the base rests it 0.4 low), no overlap with any base part, also passing under the D51i centre spring bridge (check below).
4. **Flight time and apex.** Base physics 1.02 s, apex 1.66 m; the dart model 1.08 s from the lip roller, CG apex 1.66 m above the ground, impact -59 deg nose down (nominal batch -53 to -42).
5. **The righting leg is rarely needed at the D51 launch.** In 160 D51 launches with render/motion's disturbances (tip-off up to 1 rad/s and 5 deg, yaw alike, cross-wind 1.5 m/s) the dart never lands inverted: none 15, podRoll 145, 0 used the leg, largest tilt after landing 36 deg; 160 of 160 righted, planted both drills and held 45 N; rest 6.76 to 7.05 m. With the disturbances doubled (96 runs) 12 landed inverted and used the leg, 12 of them also righted, anchored and held. At the D50 launch 91 of 160 needed the leg. The faster, flatter D51 shot hits nose down and the dart falls onto a flank, which a pod roll fixes. The page flies one of the leg runs (batch search_d51_s103.json run 90: tip-off -1.97 rad/s and -9.3 deg, yaw +1.25 rad/s, cross-wind +1.94 m/s) so the leg's job is visible; it is not the typical D51 landing. `python -m tools.system_sim --pick pick_d51_podroll.json` flies the representative nominal run (pod roll, rest at the median).
6. **Line out.** TIMELINE: 4.6 m after the flight, tow to 1.6 m, reel-in to 0.4 m. Here: 6.77 m at the impact, 7.15 m once the dart is at rest, 1.27 m at the tow cap (the dart 0.9 m off the lip roller; line out counts from the load state and includes the 0.28 m from the pusher to the roller once the dart is off the carriage). The spool holds 12 m. The page reads the TIMELINE's tow and reel-in lengths as distances from the lip roller.
7. **The tow moves the rover.** The TIMELINE winds 3.0 m in the tow with the base fixed and the dart anchored, which only works if the rover moves: here it winches itself 5.83 m toward the anchor at the 40 N tow limit (the rover at 0.092 m/s). That is a stuck rover dragged at the limit; the firmware TOW state stops when the tension reaches max_n, so a free-rolling rover ends the tow by the cap with the tension below the limit. The tow pitch is simulated with the line from the D51 lip roller top (0.42 m up): at the start of the tow (3 deg down to the tail) the dart pitches 10.8 deg nose up at 40 N; rerun with the roller at the 0.9 m cap (line 24 deg) it pitches 11.2 deg and the anchors let go at 44.9 N (at the start 46.1 N): the steeper line costs about 1.2 N of holding, still above the 40 N limit (sim_pick_d51_cap.json). The page shows the start-of-tow pitch through the whole tow. The D51 tow cap is 0.9 m at 40 N now (three springs hold the carriage on its stop).
8. **Cock slack: resolved by the interleaved cock.** The TIMELINE now cocks in 16 forward steps with a take-up after each (395 deg forward, 879 deg backward, 19.2 s here): the slack between the eye and the pusher peaks at 15 mm (params cock_steps max_slack_mm 14.2), counted here from the carriage draw less the line wound once the pin is out. The fire run draws the last 17 mm after the final take-up (D51.md short-cock note). The small loop is drawn hanging free and the check below finds no base part in its way. The previous one-shot cock left 224 mm of slack that had nowhere to go.
9. **Durations.** The TIMELINE is schematic; real time here: fire 0.6 s -> 0.3 s, anchor 4.0 s -> 10.2 s, tow 6.0 s -> 67.0 s, release 2.0 s -> 12.2 s, reel_in 3.0 s -> 4.4 s, approach 4.0 s -> 30.4 s; the cock and take-up 19.2 s (TIMELINE step durations). The dart's own landing, righting and anchoring take 18.3 s.
10. **Reel-in end.** D51.md section 6 ends REEL_IN at about 1.5 m of line and runs APPROACH (30 percent) from there; the TIMELINE reels in at full duty to 0.4 m. The page follows the TIMELINE.
11. **The dart rests off the line axis** by 51 mm to the right (cross-wind +1.94 m/s); the base assumes the dart on the axis. Harmless for the line over the lip roller groove.
12. **Agree:** the tail knot (v35 parts.json (154.2, 3.5, -2.4) and the base's tie() both put it at rail (76.4, -3.5, 82.2): eye, pusher hole and knot collinear within 0.0 mm), dart mass 249.6 g, folded envelope, the tail tie, the launch speed and stroke (item 2).
13. **Sim contact.** The sim's soft contact lets the dart dip 2.4 mm into the ground in the bounce and about 0.2 mm at rest (render/motion README).

## Checks

Dart (folded surface points) and line (eye to knot) against every posed base mesh; depth inside a part in mm (over 0.3 counts; the line may touch the reel cover at the eye and the lip roller groove).

| state | t (s) | dart inside | line inside |
|---|---|---|---|
| load | 1.0 | none | none |
| cock step, slack 15 mm | 2.7 | none | none |
| cock step, slack 14 mm | 3.9 | none | none |
| cock step, slack 14 mm | 5.1 | none | none |
| cock step, slack 15 mm | 6.3 | none | none |
| cock step, slack 14 mm | 7.5 | none | none |
| cock step, slack 14 mm | 8.7 | none | none |
| cock step, slack 14 mm | 9.9 | none | none |
| cock step, slack 15 mm | 11.1 | none | none |
| cock step, slack 14 mm | 12.3 | none | none |
| cock step, slack 14 mm | 13.5 | none | none |
| cock step, slack 14 mm | 14.7 | none | none |
| cock step, slack 15 mm | 15.9 | none | none |
| cock step, slack 14 mm | 17.1 | none | none |
| cock step, slack 14 mm | 18.3 | none | none |
| cock step, slack 14 mm | 19.5 | none | none |
| cock step, slack 11 mm | 20.68 | none | none |
| cock step, slack 17 mm | 22.01 | none | none |
| cock step, slack 15 mm | 158.75 | none | none |
| cock step, slack 14 mm | 159.95 | none | none |
| cock step, slack 14 mm | 161.15 | none | none |
| cock step, slack 14 mm | 162.35 | none | none |
| cock step, slack 15 mm | 163.55 | none | none |
| cock step, slack 14 mm | 164.75 | none | none |
| cock step, slack 14 mm | 165.95 | none | none |
| cock step, slack 14 mm | 167.15 | none | none |
| cock step, slack 15 mm | 168.35 | none | none |
| cock step, slack 14 mm | 169.55 | none | none |
| cock step, slack 14 mm | 170.75 | none | none |
| cock step, slack 14 mm | 171.95 | none | none |
| cock step, slack 15 mm | 173.15 | none | none |
| cock step, slack 14 mm | 174.35 | none | none |
| cock step, slack 14 mm | 175.55 | none | none |
| cock step, slack 11 mm | 176.724 | none | none |
| take-up end | 21.2 | none | none |
| release | 22.031 | none | none |
| stroke half | 22.051 | none | none |
| slide / exit 0 ms | 22.075 | none | none |
| slide / exit 10 ms | 22.085 | none | none |
| slide / exit 20 ms | 22.095 | none | none |
| slide / exit 30 ms | 22.105 | none | none |
| slide / exit 40 ms | 22.115 | none | none |
| slide / exit 50 ms | 22.125 | none | none |
| slide / exit 61 ms | 22.135 | none | none |
| slide / exit 71 ms | 22.146 | none | none |
| slide / exit 81 ms | 22.155 | none | none |
| approach 0.00 | 126.696 | none | none |
| approach 0.05 | 128.2 | none | none |
| approach 0.10 | 129.75 | none | none |
| approach 0.15 | 131.25 | none | none |
| approach 0.20 | 132.75 | none | none |
| approach 0.25 | 134.3 | none | none |
| approach 0.30 | 135.8 | none | none |
| approach 0.35 | 137.3 | none | none |
| approach 0.40 | 138.85 | none | none |
| approach 0.45 | 140.35 | none | none |
| approach 0.50 | 141.85 | none | none |
| approach 0.55 | 143.4 | none | none |
| approach 0.60 | 144.9 | none | none |
| approach 0.65 | 146.4 | none | none |
| approach 0.70 | 147.95 | none | none |
| approach 0.75 | 149.45 | none | none |
| approach 0.80 | 150.95 | none | none |
| approach 0.85 | 152.5 | none | none |
| approach 0.90 | 154.0 | none | none |
| approach 0.95 | 155.55 | none | none |
| approach 1.00 | 157.044 | none | none |
| seated | 157.25 | none | none |
| re-cocked | 177.244 | none | none |

Lowest point of the dart above the ground (mm) while it lies on it: righting -1.52 to 1.34; anchor -0.21 to -0.16; release -0.42 to -0.0; reel_in 0.0 to 0.0.

## Approximations

- The approach is kinematic: the tail lifts once it is 0.3 m from the lip roller, the dart hangs from the line under the roller, its body rolls over the roller (hull tangent to it) and it tips into the cradle; no sim, no friction.
- Release: the drills screw out while the pods fold back to 13 deg at the anchor's rate, then the pods fold at the worm's free speed; the nose comes down as the anchors let go.
- The pods and leg come from the sim's joint angles; the augers spin at 45 rpm while the sim drills (render/motion).
- The cock slack is drawn as a free hanging catenary (see 8).
