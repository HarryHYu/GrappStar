# The photos of the wiper motor are here: what now?

For the session that does it. **One file is written by hand, the computer needs about 6 minutes.** Played through twice on 24 Dec 2026 with drawn photos of two pretended motors. No real photo was measured yet, nothing printed.

**What must have come in.** Three sharp photos (from above, left, front), motor and card not moved between them, all four big corner holes in each. And one answer: *does an M3 x 8 screw screw into the holes at the edge of the gearbox, or drop through, or are the old cover screws there?* Something missing: ask only for that.

## 1. From photos to sizes (python3 with `opencv-python-headless pillow numpy`), in `testkit/photo_sizes`

```
python3 photo.py clean  PHOTOS --out work            only pixels are kept. Real photos never go into the repository (git leaves out work/)
python3 photo.py motor find work/top.png work/left.png work/front.png --out work        must say 74 of 74 dots, or nearly
python3 photo.py zoom work/top.png --box 1450,1050,2450,1950          the motor alone, with pixel numbers. The same for the other two
python3 photo.py motor solve work/points.json --write work/motor.json
```

**`work/points.json` is the one file you fill in.** Each ring as `{"mid": [x, y], "size": [wide, high]}`, 3 pixels wrong is fine. [`read_A.json`](read_A.json) is a filled one.

- `rim`, `rim_in` (the opening), `wheel` (over the teeth), `pin` (its **top** end), `crank` (a second pin on the wheel, top end), `ear1` to `ear3` (the **holes**), `hub` (a raised middle): in two photos at least. Partly hidden: 8 single points where the edge is seen. Fully hidden: leave it out of that photo. Not on this motor: delete the name.
- `can_edge_a`, `can_edge_b`: two points on each long side of the can, only in the photo from above. They also tell a mirrored motor.
- `ears_fixed`: `own` (old screws), `m3` (an M3 screws into the hole), `from below` (it drops through). No photo shows this.

**Look at `work/check_*.jpg`:** every red ring must lie on its edge. A size is wrong by 0.35 mm at most when they do (tried on drawn photos only).

## 2. From sizes to verdict and files (the Python of the CAD), in `base`

```
export GRAPPSTAR_BUILD=D51 BAMBU_STUDIO="bash tools/bambu_x2d/bambu_studio.sh run"        (tools/ready_to_print.py says how to get it)
../kedge/.venv/bin/python -m tools.motor_day ../testkit/photo_sizes/work/motor.json           1.5 minutes: only looks
../kedge/.venv/bin/python -m tools.motor_day ../testkit/photo_sizes/work/motor.json --make    3.5 minutes: writes all below
```

`--make --out FOLDER` is a rehearsal: the repository stays as it is.

All sizes land in one file, `spec/motor_measured.json`; everything reads that. **YES** writes the check sheet alone, files 4 and 6 anew, and the answer in `print_sets/motor_answer`. **NO** names the size, writes picture and sentence and no print file. "CLOSE" beside a size: ask for that one with a caliper first.

| | Printed again | Machine time |
|---|---|---|
| Check sheet, alone | goes to the student **today** | 14 min |
| File 4, plastic PLA: cover, disc, loose ring, helpers | only when the sheet fitted | 5 h 25 |
| File 6, black: cover, disc, loose ring | only when file 4 fits and the motor test on the table is passed | 5 h 20 |
| All other files (0, 1, 2, 3, 5), also those already printed | **stay good**: the motor plate, shaft and gears do not know the motor | 0 |

Only `motor_cover`, `motor_disc` and the check sheet change shape. The motor may be turned a few degrees in the machine, so that its screws miss the three screws of the motor plate: the program does that.

## 3. What goes back to the student

**One picture** (`picture.jpg`), **one file** (`4_FIRST_check_sheet_PLA.3mf`), **one sentence** (`sentence.txt`). Nothing else that day. "Yes, it looks the same": send file 4. "No": a photo from straight above with the sheet on it, read the points again; 14 minutes are lost, not five hours.

| The answer to pretended motor A: yes | The answer to pretended motor B: no |
|---|---|
| ![check sheet on the gearbox](answer_A.jpg) | ![the opening is too small](answer_B.jpg) |

## 4. If it says NO

| Size | What we change in `base/cad/parts/motor.py` | Printed parts that are lost |
|---|---|---|
| `rim_in_d` opening too small | `R_J`, the size of disc, ring and shaft foot | the motor shaft (in 3, plate 2, and in 5c) |
| `ears[..]` a hole too near the middle | `from below` first: it needs 3 mm less. Then `R_J` with `R_PKT` | none, or the motor shaft |
| `wheel_d` wheel too small for the screws | `SCREW_R` | none |
| `crank_r`, `crank_d` second pin | the slot in `disc_solid` | none |
| `wheel_below_rim` wheel stands too high | the hollow in `cover_solid` | none |
| "would touch another part" | draw first, promise nothing | unknown |

## 5. The same day, by hand

1. `python -m tools.stages 2`, then `python -m tools.print_sets howto`: the building sheet loses the word guess. Look at both PDFs.
2. `docs/build/START_HERE.md`: rows 7 and 9, and the row with the size of the gearbox. A line in `base/spec/DECISIONS.md`. Then the parent rebuilds the student folder.
3. While the student prints the sheet: `bash run_all.sh d51` (about an hour). `motor_day` checks the motor against the machine at rest, this checks every position. Red: do not send file 4.
4. Delete `work/`. Commit `motor_measured.json`, the print files, the sheets. No photo.

**Not known from any photo:** how strong the motor is, which way it turns, whether the white wheel wobbles, how long the can is (drawn 100 mm). The test of the motor alone comes after file 4.

*Try it yourself:* `rehearse.py A FOLDER` (fits: mirrored, white wheel 2 mm larger, pin 3 mm longer, one screw hole 4 mm elsewhere) and `rehearse.py B FOLDER` (does not: opening 52 mm, 56 needed). `test_motor_day.py` runs both, 8 minutes.
