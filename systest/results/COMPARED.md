# Whole missions, run again and compared

Made by `systest/again.py`, do not change by hand. All of it is a simulation: no motor, no soil and no dart was in it.

- **Before:** dart program 5.0, launcher program 3.0.8, project at 9dd68adf, run 2026-12-24 10:32 UTC: **23 of 23 passed.**
- **Now:** dart program 5.1, launcher program 3.0.8, project at 809b2068, run 2026-12-24 11:35 UTC: **23 of 23 passed.**
- **What "passed" means now:** in 22 the mission ran to its end with the dart back home. In 1 the right answer is to stop before that, and it stopped: power_fire.
- **Between the two:** the launcher's or the rover's program or the pretend world changed too, so a difference need not come from the dart.

| Mission | Before | Now | Result | Highest pull on the dart now | What is different |
|---|---|---|---|---|---|
| `nominal` | passed | passed | **same** | 42 N |  |
| `no_drag_in` | passed | passed | **same** | 39 N |  |
| `nominal_uncal` | passed | passed | **same** | 14 N |  |
| `tow_stiff` | passed | passed | **same** | 41 N |  |
| `stall_cock` | passed | passed | **same** | 40 N |  |
| `power_cock` | passed | passed | **same** | 40 N |  |
| `power_cock_late` | passed | passed | **same** | 40 N |  |
| `power_creep` | passed | passed | **same** | 11 N |  |
| `power_tow` | passed | passed | **same** | 11 N |  |
| `power_hold` | passed | passed | **same** | 40 N |  |
| `power_retrieve` | passed | passed | **same** | 39 N |  |
| `power_fire` | passed | passed | **same** | 0 N |  |
| `dart_never_anchors` | passed | passed | **passes, another way** | 39 N | the dart's states: gone LANDED, new nothing |
| `dart_drags20` | passed | passed | **passes, another way** | 20 N | steps: gone nothing, new TOW<br>the launcher's reports: gone nothing, new ABORTED |
| `snag_retrieve` | passed | passed | **same** | 39 N |  |
| `usb_unplug_tow` | passed | passed | **same** | 39 N |  |
| `usb_glitch_retrieve` | passed | passed | **same** | 39 N |  |
| `serial_garbage` | passed | passed | **same** | 40 N |  |
| `nogo_reshoot` | passed | passed | **same** | 39 N |  |
| `dart_wifi_drop` | passed | passed | **same** | 40 N |  |
| `dart_silent_drilling` | passed | passed | **passes, another way** | 39 N | steps: gone nothing, new ANCHOR<br>the dart's states: gone nothing, new LANDED; ANCHORING<br>the launcher's reports: gone nothing, new ABORTED |
| `brownout_tow` | passed | passed | **same** | 15 N |  |
| `coast_40ms` | passed | passed | **same** | 40 N |  |

Time counts as different from 5 percent and 10 seconds on, the highest pull (test pull and tow) from 3 N on. Smaller steps come from the computer itself.

## Questions to the person

- New, in 1 of 23 missions (dart_silent_drilling): "ANCHOR: ANCHOR failed: dart did not anchor: dart sequence aborted: no WiFi # s: stopped in deploy "
- New, in 1 of 23 missions (dart_silent_drilling): "ANCHOR: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- New, in 1 of 23 missions (dart_drags20): "TOW: TOW failed: base refused wait: ABORTED"

Only the first 90 letters of a question are kept. A number stands as #.
