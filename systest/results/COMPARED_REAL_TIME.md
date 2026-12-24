# Whole missions, run again and compared

Made by `systest/again.py`, do not change by hand. All of it is a simulation: no motor, no soil and no dart was in it.

- **Before:** launcher at double speed, dart program 5.0, launcher program 3.0.8, project at 9dd68adf, run 2026-12-24 10:32 UTC: **23 of 23 passed.**
- **Now:** launcher at its true speed, dart program 5.0, launcher program 3.0.8, project at 1d4c7d78, run 2026-12-24 11:08 UTC: **21 of 23 passed.**
- **What "passed" means now:** in 20 the mission ran to its end with the dart back home. In 1 the right answer is to stop before that, and it stopped: power_fire.
- **Between the two:** only the dart's program is different.

| Mission | Before | Now | Result | Highest pull on the dart now | What is different |
|---|---|---|---|---|---|
| `nominal` | passed | passed | **same** | 43 N |  |
| `no_drag_in` | passed | passed | **same** | 40 N |  |
| `nominal_uncal` | passed | passed | **same** | 14 N |  |
| `tow_stiff` | passed | passed | **same** | 39 N |  |
| `stall_cock` | passed | passed | **passes, another way** | 40 N | the launcher's reports: gone nothing, new STALL |
| `power_cock` | passed | passed | **passes, another way** | 40 N | steps: gone nothing, new COCK |
| `power_cock_late` | passed | passed | **passes, another way** | 39 N | steps: gone nothing, new COCK |
| `power_creep` | passed | passed | **passes, another way** | 11 N | steps: gone nothing, new CHECK<br>the dart's states: gone nothing, new IDLE; ANCHORING; ANCHORED; RELEASING<br>the launcher's reports: gone CREEP, new ABORTED |
| `power_tow` | passed | passed | **passes, another way** | 11 N | steps: gone nothing, new CHECK |
| `power_hold` | passed | passed | **passes, another way** | 40 N | steps: gone nothing, new TOW |
| `power_retrieve` | passed | passed | **passes, another way** | 40 N | steps: gone nothing, new RETRIEVE |
| `power_fire` | passed | passed | **same** | 0 N |  |
| `dart_never_anchors` | passed | passed | **passes, another way** | 39 N | the dart's states: gone LANDED, new nothing |
| `dart_drags20` | passed | passed | **passes, another way** | 20 N | steps: gone nothing, new TOW<br>the launcher's reports: gone nothing, new ABORTED |
| `snag_retrieve` | passed | FAILED | **worse** | 40 N | now fails: DART_STUCK reported in RETRIEVE: []<br>steps: gone RETRIEVE, new nothing<br>the launcher's reports: gone FAULT, new nothing |
| `usb_unplug_tow` | passed | passed | **same** | 40 N |  |
| `usb_glitch_retrieve` | passed | passed | **same** | 39 N |  |
| `serial_garbage` | passed | passed | **same** | 39 N |  |
| `nogo_reshoot` | passed | FAILED | **worse** | 39 N | now fails: mission DONE: ABORTED operator STOP; seated: plant seated False, tel sw {'H': 1}<br>ended DONE, now ABORTED<br>steps: gone DONE, new nothing<br>the launcher's reports: gone SEATED, new ABORTED |
| `dart_wifi_drop` | passed | passed | **same** | 40 N |  |
| `dart_silent_drilling` | passed | passed | **same** | 39 N |  |
| `brownout_tow` | passed | passed | **same** | 15 N |  |
| `coast_40ms` | passed | passed | **passes, another way** | 39 N | the launcher's reports: gone CREEP, new ABORTED |

Time counts as different from 5 percent and 10 seconds on, the highest pull (test pull and tow) from 3 N on. Smaller steps come from the computer itself.

## Questions to the person

- New, in 2 of 23 missions (power_cock, power_cock_late): "COCK: COCK failed: base refused wait: BASE_RESET# The launcher may be drawn: keep clear of the r"
- New, in 2 of 23 missions (power_cock, power_cock_late): "COCK: Cock the launcher now? It takes about a minute of small moves; STOP works at any time# Fro"
- Only before, in 1 of 23 missions (snag_retrieve): "RETRIEVE: RETRIEVE failed: the dart did not come home (DART_STUCK final approach: tension over # N)"
- Only before, in 1 of 23 missions (snag_retrieve): "RETRIEVE: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- New, in 1 of 23 missions (power_tow): "CHECK: CHECK failed: base refused wait: BASE_RESET# The base restarted (power or USB): check it b"
- New, in 1 of 23 missions (power_creep): "CHECK: CHECK failed: the line never got tight at # N (# m came in, ended: no end of the win"
- New, in 1 of 23 missions (power_creep): "CHECK: The winch pulls the rope now# Is everybody # m away from the rope, to the side, and behind"
- New, in 1 of 23 missions (power_retrieve): "RETRIEVE: RETRIEVE failed: base refused wait: BASE_RESET# The base restarted (power or USB): check i"
- New, in 1 of 23 missions (power_hold): "TOW: TOW failed: base not connected (SerialException: [Errno #] could not open port /home/user/"
- New, in 1 of 23 missions (dart_drags20): "TOW: TOW failed: no LIMIT or SEATED event from the base in # s"

Only the first 90 letters of a question are kept. A number stands as #.
