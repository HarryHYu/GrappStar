# When the five sizes come

For the assistant who turns the student's five numbers into the black print files. **Rehearsed on 24 December 2026 with invented numbers, on copies. No real number has come yet, nothing black is printed.**

**The numbers are read from the big plastic dart that is already printed** (table 3 in `kedge/pack_v37/KEDGE_v37_after_the_print.pdf`, or the last table of `SECOND_EVENING.pdf`). Not from the small plate of round 11: its parts have no such sizes. The small plate answers other questions (ring, bridge, key).

**About 1 hour and a half, most of it waiting.** 4 processors, 15 GB of memory, 5 GB of disk for each copy.

## 1. Look at the numbers first (2 minutes)

```
python3 kedge/round11/five_sizes.py pin=5.60 shaft=8.90 cover=26.30 tray=22.12 body=22.20 filed=0.1
```

`filed` = how much wider the hole in the leg was made, 0 if the piece went in by thumb. It ends in one of three ways:

| It says | Then |
|---|---|
| **ASK THE STUDENT FIRST** | send the words it prints, nothing else. The student measured again and the number stays? Add the word `sure` |
| **STOP** | the printer is too far off. Do not start the chain. Send the words |
| **GO ON** and a line `export KOV_FIT=...` | copy that line, step 2 |

Do not use `fits_from_test.py` alone. It takes a missing number for a perfect one, and "AT ITS LIMIT" there comes already with a normal printer (0.1 mm) and does not tell whether the parts still go in.

**No caliper?** A ruler reads to 0.3 mm, the table reacts to 0.03. Do not type ruler numbers. Ask by feel (numbers 2 to 5 of `SECOND_EVENING.pdf`) and set by hand:

| The student says | Set |
|---|---|
| everything went in by thumb | nothing. Run step 3 without `KOV_FIT`, or use the files as they are |
| covers had to be filed | `"cover_side": 0.25` |
| lower tray had to be filed | `"deck1_side": 0.25` (its limit) |
| hole in the leg had to be filed | `"leg_hex": 0.10` |
| round shaft turns stiffly | `"run": 0.50` |

These steps are a judgement, not a sum.

## 2. A copy, never the real folder (10 minutes the first time)

```
git clone --shared . /SOME/SCRATCH/dart_new && cd /SOME/SCRATCH/dart_new
python3 -m venv kedge/.venv && kedge/.venv/bin/pip install -r kedge/requirements.txt mujoco numba
apt-get install -y prusa-slicer
mkdir -p /SOME/SCRATCH/nm && (cd /SOME/SCRATCH/nm && npm init -y && npm i @dimforge/rapier3d-compat@0.14.0)
ln -sfn /SOME/SCRATCH/nm/node_modules kedge/sim_righting/v37_check/node_modules
export NODE_PATH=$(npm root -g)
```

- **Exactly 0.14.0.** The link in the repository points to a folder that is gone. With the newest version (0.21.0) the *unchanged* dart rights itself in only 166 of 170 runs instead of 170, and it looks like a fault of the new sizes.
- Bambu Studio is wanted for the last look at the files: set `BAMBU_STUDIO` as in `base/tools/ready_to_print.py`. Without it step 6 writes the files and says NOT OPENED.

## 3. The chain

```
export KOV_FIT='{"cover_side": 0.25, "deck1_side": 0.25, "leg_hex": 0.09}'      # the line from step 1
for k in 1 2 3 5 6 4 7; do kedge/round11/run_all39.sh $k $k || break; done
```

Keep `KOV_FIT` set in the same window for all steps. Minutes with two chains side by side on 4 processors:

| Step | Minutes | Good when |
|---|---|---|
| 1 CAD | 6.5 | no `WARNING`, `parts: 69` in `out39.gen.log` |
| 2 drills, needle, key | 2.5 | `touches in 0 of 18 turns` twice, needle `CLEAR` |
| 3 parts against each other, launcher, righting | 25 | `CHECK CLEAN`, `FITS`. **Then read `out39.righting.log` yourself: 80/80, 20/20, 20/20, 10/10, 40/40.** The script does not stop when one is missing |
| 5 wires | 2 | `WIRE PATHS OK`, `WIRE ROOM OK` |
| 6 print files, sheets | 6 | `PLATE MESHES WHOLE`, `SLICES OK`, seven to nine lines with `OK` |
| 4 strength, walls | 16, alone (up to 12 GB) | `ALL STEP VALID` |
| 7 pictures | 2 | `hardware: ... OK` |

**Did the sizes really arrive?** `python3 -c "import json; print(json.load(open('kedge/out39/parts.json'))['P']['FIT'])"` must show your numbers. The covers must be 26.30 minus twice `cover_side` wide.

**Look at one strength number yourself:** in `phys39/calc37.json` under "leg drive chain", link "4 cheek ring", `SF_70pc`: 1.61 in the drawing, 1.56 with a normal printer. Under 1.4: ask the dart session before anything is printed. No step stops for it. It falls when `leg_hex` grows.

**These lines are not faults:** the known ceiling warning in one arm's motor tube; the note about wire 9; `divide by zero` from trimesh; "nose first False" at 4.24 m/s.

## 4. What the rehearsal gave

| | Normal printer | Fat printer |
|---|---|---|
| Invented numbers: pin, shaft, cover, tray, body, filed | 5.60 8.90 26.30 22.12 22.20 0.1 | 5.80 9.25 26.50 22.30 22.00 0.35 |
| New gaps: cover, tray, leg, shaft | 0.25 0.25 0.09 0.40 | 0.40 0.25 0.15 0.60, all at their limits |
| `five_sizes.py` | GO ON | first asks, then with `sure`: STOP, the tray would be 0.05 mm a side too wide. Run all the same, to see the chain |
| What changes | covers 0.2 narrower, lower tray 0.1, leg's hole | covers 0.5 narrower, lower tray 0.1, leg's hole, holes in arms, caps, body and motor holder |
| Parts against each other | CHECK CLEAN | CHECK CLEAN |
| Launcher, wires, needle, drills | all good | all good |
| Righting, version 0.14.0 | 170 of 170 | 170 of 170 |
| Print files | closed meshes, opened in Bambu Studio | the same |
| Weight | 252.4 g (was 252.5) | 252.1 g |
| Strength | the leg's piece turns a little more in its hole; nothing else over 4 % | **the leg gets weaker at its hole:** safety 1.23 instead of 1.61 with 70 % of the load on one side (1.72 instead of 2.26 with equal load). The piece turns 12 degrees in its hole instead of 5. Hinge caps: 9 mm3 thinner than 1.2 mm, was 0. **The chain still ends green** |
| Picture book, screws | word for word the same: 5 screws, 7 inserts, 2 nuts, 4 paperclips | the same |

**Green does not mean it fits.** The checks look at the drawing. They were green for the fat printer too, whose tray would jam. Only the sum in step 1 knows the printer.

**Black is not grey.** The numbers come from PLA. Black nylon comes out a little different. So the first black print is the small one (the leg's piece and the leg's end), tried by hand, before the big plate.

## 5. Bring it home

1. Ask the owner of the dart's files (dart session) to take the numbers into the `FIT` table of `kedge_v37.py`. Not `KOV_FIT` for ever: the next one who runs the chain would lose them.
2. Copy only `pack_v39` back. **The new files have the same names as the old ones.** Take the old folder `WAIT_for_the_five_sizes` away and give the new one a name with the date, for example `PRINT_black_with_your_sizes_2027_01_20`. One wrong file costs 6.5 hours of printing.
3. Write the five numbers, the gaps and the date into a text file beside them.
4. Tell the owners of `docs/student` which file is new.

## 6. What to answer the student

> "Thank you, your numbers are good. Your printer makes the plastic about __ mm too wide. That is normal. I made the covers __ mm and the tray __ mm narrower. Now print only the small black piece first (45 minutes, dry roll). Does the small six-sided piece go into the leg by thumb? Yes: then the big black plate. No: tell me, do not file the black plastic yet."

Not before the hand-ins, and only when the other two gates are open (drill in the soil, `BLACK_DART_EVENINGS`).
