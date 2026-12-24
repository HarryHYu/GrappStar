# Statements that the new sum of the drill's sleeve has made wrong

24 December 2026, lines as of this commit. Nothing changed here, only listed. Why: `SLEEVE_OWN.md`, `PROOF_LOAD.md`.

| File, line | It says | Right is |
|---|---|---|
| `kedge/round37.py` 61 (run sheet, section 9) | bucket 2 kg and 3.8 kg, ten times each | 3.0 kg, four sides, no motor in the arm, cord 69 mm from the open end. PLA 2.0 kg |
| same line | 2 kg is a 40 N pull, 3.8 kg a 75 N pull | the drill leans: 2 kg is 30 to 40 N of rope, 3.8 kg 57 to 75, with both drills |
| same line | white lines at the ring, the thin sleeve over the paperclip | 17 mm from the open end first, then at the groove |
| same line | breaks at about 3 kg of rope (one), 6 kg (both) | that is where the limit of 20 MPa lies: 2 to 3 and 4 to 6 kg. Good layers break at 3 to 4.5 and 6 to 9 kg |
| `kedge/round37.py` 45 | first 2 kg, then 3.8 kg | first 1.5 kg, then 3.0 kg |
| `kedge/round11/layers.py` 11, `checks/layers.txt` 19 | drill's ring over the paperclip, 75 N on one drill: 13.65, 9.10, 5.46 times safe | that is only the straight pull along the drill. Sideways it is far weaker: at 75 N on one drill it breaks. **The most misleading line** |
| `kedge/CLAUDE.md` 174, `docs/test_runs/2026-12-24_dart_round11.md` 41 | PLA drills up to 40 N; a thicker ring helps little | PLA reaches its 15 MPa at 31 to 44 N with both drills, 15 to 22 N with one. The thicker ring does not help at all, the worst place is elsewhere |
| `docs/test_runs/2026-12-24_dart_round11.md` 83 | the lip holds the paperclip 8 times over | right, but only for the straight pull |
| `kedge/V37_PROGRESS.md` 184 | hub wall over the wire: SF 5.9 across the layers | the same: only the straight pull |
| `docs/review/attack_dart/ATTACK_DART.md` 91 | white lines at the ring | 17 mm from the open end too |
| `docs/review/attack_dart11/ATTACK_DART11.md` 52, 98 | the sleeve over the paperclip; 64 and 32 N, breaks at 64 to 96 and 32 to 48 N | end of the arm's neck; 40 to 57 and 20 to 29 N, breaks at 60 to 88 and 30 to 44 N |
| `kedge/round37.py` 59, `kedge/DART_PULLTEST.md` 82 | tail within 20 degrees | not wrong, but the load is then no longer shared evenly: at 14 degrees one drill took two thirds. Under 10 is better |

The papers say "the leg's small six-sided piece breaks first" (`V37_PROGRESS.md` 578, 638, 673). That is about standing up, not about the rope: still right.
