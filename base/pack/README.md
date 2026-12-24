# Old: do not print

These are the test pieces of an older base (D50, November 2026). The present base is in `base/stages`: stage 1 there is its fit test.

**Made again on 24 December 2026** (`python -m tools.risk_coupon` from `base/`), because the fits had changed since. A piece or a file from before that day is wrong even for its own purpose. CALCULATED from the drawings, nothing printed:

| What | Before | Now |
|---|---|---|
| Every gear distance | 44.33, 49.60, 72.10, 82.60; small plate 27.10 mm | 44.48, 49.75, 72.25, 82.75; small plate 27.25 mm: all 0.15 more |
| Play in the gears' teeth | 0.15 mm | 0.45 mm |
| Bore on the 20 mm shaft with its key, play | 0.3 mm (tiles 0.20, 0.30, 0.40) | 0.5 mm (tiles 0.40, 0.50, 0.60) |
| Small clip and snap pins, play | 0.25 and 0.35 mm | 0.40 and 0.50 mm |
| Two levers of the shear pin test, thickness | 15.5 and 9.5 mm | 16.0 and 10.0 mm |
| Stop finger of the swing arm, length | 64.4 mm | 64.9 mm |

Bambu Studio 02.09.02.65 slices all three plates, with the settings of the sheets: 8.3 h and 199 g (PLA), 12.2 h and 210 g (black), 3.8 h and 88 g (small tiles). Two warnings, the same as with the old files: `rc3_fork` and `rc7_spigot` hang in the air at one spot. The black plate's rim ends 0.2 mm from the edge of the bed. One more reason not to print them as they are.
