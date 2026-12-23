Run with a Python that has trimesh, manifold3d, shapely, matplotlib. Each program ends within about 90 seconds. Outputs: `out/`.
| Program | For attack |
|---|---|
| bearing_ribs.py, rib_strength.py | 1 |
| hang_fire.py | 2 (part 4), 4 (parts 1, 2, 5), 6 (part 3) |
| emergency_crank.py | 3 |
| fat_fit.py, fat_fit_fine.py, gear_play.py | 5 |
| rules_count.py | 7 |
| unmeasured.py, motor_room.py (run from base/ with manifold3d 3.5.4) | UNMEASURED.md |
| book1_order.py, book1_balance.py, book1_time.py | ATTACK_BOOK_1.md |
| **Second report** | |
| jam/build.py, jam/jam.cpp: `python3 jam/build.py folder`, then `folder/jam`, `folder/jam ways`, `stops`, `swapped` | part 1, 2, 3 (wires). Uses copies, changes nothing in firmware/ |
| hand_shot_ways.py | part 2 |
| motor_shift.py | part 3 |
| out/build_check_rerun.txt | the team's own `tools.build_check`, run again |

`fat_fit.py` uses coarse layers for tall parts: its small overlaps for the lugs, the shaft in the walls and the round plate at d = 0.05 and 0.10 are false touches from the steps. `fat_fit_fine.py` repeats those with 0.2 mm layers and counts. There "round plate in the outer wall" still includes 8.6 mm3 per 0.05 of plain face contact under its flange, which is not a fit; the lugs' 2.7 mm3 at 0.10 is the point where the gap is exactly used up.

**ATTACK_FIX.md:** `fix/export_shapes.py` and `fix/strength_at_three_errors.py` run in `base/` of helper/launcher-fix; then `fix/blow.py shapes.pkl` and `fix/key_fit.py shapes.pkl`.
