# Whole missions, run again and compared

Made by `systest/again.py`, do not change by hand. All of it is a simulation: no motor, no soil and no dart was in it.

- **Before:** dart program 4.7, launcher program 3.0.8, project at 53709d73, run 2026-12-24 08:52 UTC: **23 of 23 passed.**
- **Now:** dart program 4.9, launcher program 3.0.8, project at 9198ee00, run 2026-12-24 10:01 UTC: **23 of 23 passed.**
- **What "passed" means now:** in 22 the mission ran to its end with the dart back home. In 1 the right answer is to stop before that, and it stopped: power_fire.
- **Between the two:** the launcher's or the rover's program or the pretend world changed too, so a difference need not come from the dart.

| Mission | Before | Now | Result | Highest pull on the dart now | What is different |
|---|---|---|---|---|---|
| `nominal` | passed | passed | **same** | 43 N |  |
| `no_drag_in` | passed | passed | **same** | 40 N |  |
| `nominal_uncal` | passed | passed | **same** | 14 N |  |
| `tow_stiff` | passed | passed | **same** | 41 N |  |
| `stall_cock` | passed | passed | **same** | 40 N |  |
| `power_cock` | passed | passed | **same** | 40 N |  |
| `power_cock_late` | passed | passed | **same** | 40 N |  |
| `power_creep` | passed | passed | **slower** | 11 N | the launcher's reports: gone LIMIT; ABORTED, new CREEP<br>246 s, now 278 s |
| `power_tow` | passed | passed | **slower** | 11 N | the launcher's reports: gone ABORTED; LIMIT, new CREEP<br>237 s, now 272 s |
| `power_hold` | passed | passed | **passes, another way** | 39 N | the launcher's reports: gone ABORTED, new nothing |
| `power_retrieve` | passed | passed | **same** | 39 N |  |
| `power_fire` | passed | passed | **another test, passes** | 0 N | **the test itself was changed.** Before: power loss between the fire command and the shot: kill, restart, the mission recovers (a drawn launcher boots as drawn and never moves by itself; the seated reading is confirmed by eye). Now: power loss between the fire command and the shot: nobody saw the shot, so the launcher stays locked; a person looks, sees the spring still drawn, and the page does not shoot again<br>ended DONE, now ABORTED<br>steps: gone FIRE; FLIGHT; LANDING_ZONE; ANCHOR; CHECK; TOW; RELEASE; RETRIEVE; DONE, new nothing<br>the dart's states: gone IDLE; FLIGHT; LANDED; ANCHORING; ANCHORED; RELEASING, new nothing<br>the launcher's reports: gone COCKED; READY; FIRED; RESET; ABORTED; LIMIT; SEATED, new nothing<br>216 s, now 47 s<br>highest pull 39 N, now 0 N |
| `dart_never_anchors` | passed | passed | **another test, passes** | 39 N | **the test itself was changed.** Before: the dart's drills are jammed: /auto still says ANCHORED (stall = stone), the dart does not hold; the check pull must catch it, release (jammed: operator frees it) and bring it home. Now: the dart's drills are jammed: ANCHORED (arms out) but it says it is NOT SURE it is in the ground; shoot again, the release jams (operator frees it), the second shot holds<br>steps: gone nothing, new TOW<br>the dart's states: gone nothing, new LANDED<br>the launcher's reports: gone nothing, new ABORTED; LIMIT<br>386 s, now 358 s<br>highest pull 6 N, now 39 N |
| `dart_drags20` | passed | passed | **passes, another way** | 20 N | steps: gone nothing, new TOW<br>the launcher's reports: gone nothing, new ABORTED |
| `snag_retrieve` | passed | passed | **same** | 40 N |  |
| `usb_unplug_tow` | passed | passed | **faster** | 40 N | the launcher's reports: gone ABORTED, new nothing<br>240 s, now 223 s<br>highest pull 14 N, now 40 N |
| `usb_glitch_retrieve` | passed | passed | **same** | 39 N |  |
| `serial_garbage` | passed | passed | **same** | 39 N |  |
| `nogo_reshoot` | passed | passed | **same** | 39 N |  |
| `dart_wifi_drop` | passed | passed | **same** | 40 N |  |
| `dart_silent_drilling` | passed | passed | **faster** | 40 N | steps: gone AIM; COCK; ARM; FIRE; FLIGHT; LANDING_ZONE; ANCHOR; RELEASE; RETRIEVE, new nothing<br>the dart's states: gone IDLE; ARMED; FLIGHT; LANDED; ANCHORING; ANCHORED; RELEASING, new nothing<br>the launcher's reports: gone COCKED; READY; FIRED; RESET; SEATED; ABORTED, new nothing<br>360 s, now 231 s |
| `brownout_tow` | passed | passed | **same** | 15 N |  |
| `coast_40ms` | passed | passed | **same** | 39 N |  |

Time counts as different from 5 percent and 10 seconds on, the highest pull (test pull and tow) from 3 N on. Smaller steps come from the computer itself.

## Questions to the person

- New, in 22 of 23 missions: "CHECK: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- New, in 22 of 23 missions: "RETRIEVE: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- New, in 21 of 23 missions: "ANCHOR: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- Only before, in 2 of 23 missions (power_fire, dart_silent_drilling): "FIRE: FIRE? The dart lands about # m out# Go near only with the red safety bar in# Look from #"
- Only before, in 2 of 23 missions (power_fire, dart_silent_drilling): "FIRE: Second confirmation: FIRE NOW? The launcher draws the last few millimetres first: the shot"
- Only before, in 1 of 23 missions (dart_silent_drilling): "AIM: Dart is home# Check the dart and the line, set the new target if needed, then shoot again#"
- Only before, in 1 of 23 missions (dart_silent_drilling): "AIM: Drive the rover # m closer to the target (it is # m away, the shot lands about # m o"
- Only before, in 1 of 23 missions (dart_never_anchors): "ANCHOR: The dart holds, but its arms may have stopped half way (depth_limited)# Then only the smal"
- Only before, in 1 of 23 missions (dart_silent_drilling): "ANCHOR: The dart holds, but its arms may have stopped half way (pods_time_limit)# Then only the sm"
- Only before, in 1 of 23 missions (dart_never_anchors): "CHECK: CHECK failed: check pull never reached the test tension: the dart may be dragging"
- Only before, in 1 of 23 missions (dart_silent_drilling): "COCK: Cock the launcher now? It takes about a minute of small moves; STOP works at any time# Fro"
- Only before, in 1 of 23 missions (power_fire): "FIRE: Cock the launcher now? It takes about a minute of small moves; STOP works at any time# Fro"
- Only before, in 1 of 23 missions (power_fire): "FIRE: The launcher does not know whether the dart is still in it (it restarted while drawn, or a"
- New, in 1 of 23 missions (dart_never_anchors): "ANCHOR: The dart is NOT SURE it is in the ground (the drills stopped early; its arms may have stop"
- New, in 1 of 23 missions (power_fire): "FIRE: The launcher did not see its own shot# The dart may have flown, or the spring is still dra"
- New, in 1 of 23 missions (dart_drags20): "TOW: TOW failed: base refused wait: ABORTED"

Only the first 90 letters of a question are kept. A number stands as #.
