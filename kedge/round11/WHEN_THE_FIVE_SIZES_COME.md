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
| **GO ON** and two lines `export KOV_FIT=...`, `export FIVE_SIZES=...` | copy both, step 2. Without the second one the last step stops |

`fits_from_test.py` asks the same questions since 24 December (a missing number, a swapped pair, a comma do not get through any more).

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
(cd kedge/sim_righting/v37_check && npm ci)
export NODE_PATH=$(npm root -g)
```

- `npm ci` takes exactly `@dimforge/rapier3d-compat` 0.14.0 from the npm registry (version and checksum stand in `package-lock.json` in that folder). Check: `node -e "import('@dimforge/rapier3d-compat').then(async m => { await m.default.init(); console.log(m.default.version()) })"` in the same folder says `0.14.0`. The simulation refuses any other version: with 0.21.0 the *unchanged* dart gets up in only 166 of 170 runs.
- Bambu Studio is wanted for the last look at the files: set `BAMBU_STUDIO` as in `base/tools/ready_to_print.py`. Without it step 6 writes the files and says NOT OPENED.

## 3. The chain

```
export KOV_FIT='{"cover_side": 0.25, "deck1_side": 0.25, "leg_hex": 0.09}'      # the two lines from step 1
export FIVE_SIZES='pin=5.6 shaft=8.9 cover=26.3 tray=22.12 body=22.2 filed=0.1'
for k in 1 2 3 5 6 4 7 8; do kedge/round11/run_all39.sh $k $k || break; done
```

Keep both set in the same window for all steps. Minutes with two chains side by side on 4 processors:

| Step | Minutes | Good when |
|---|---|---|
| 1 CAD | 6.5 | no `WARNING`, `parts: 69` in `out39.gen.log` |
| 2 drills, needle, key | 2.5 | `touches in 0 of 18 turns` twice, needle `CLEAR` |
| 3 parts against each other, launcher, righting | 25 | `CHECK CLEAN`, `FITS`. righting 80/80, 20/20, 20/20, 10/10, 40/40 (step 8 checks it) |
| 5 wires | 2 | `WIRE PATHS OK`, `WIRE ROOM OK` |
| 6 print files, sheets | 6 | `PLATE MESHES WHOLE`, `SLICES OK`, seven to nine lines with `OK` |
| 4 strength, walls | 16, alone (up to 12 GB) | `ALL STEP VALID` |
| 7 pictures | 2 | `hardware: ... OK` |
| **8 the last word** | 0 | `NOTHING STOPS THIS`. It says in words how much air is left on each side, how strong the leg's ring is, and what to change |

**Did the sizes really arrive?** `python3 -c "import json; print(json.load(open('kedge/out39/parts.json'))['P']['FIT'])"` must show your numbers. The covers must be 26.30 minus twice `cover_side` wide.

**Step 8 stops. What then?**

| It says | Change | Run again |
|---|---|---|
| a cover or the lower tray does not go in | the FIT value and the number it names. Over the limit: not the drawing, the printer first | 1 to 8 |
| upper tray does not go in | there is no FIT value for it. Dart session | |
| the leg's ring is too weak | `leg_hex` to 0.10 at most. What is still tight is filed. The ring is only this weak if the black plastic prints true to size: a printer that closes the hole again makes it stronger | 1 to 8 |
| results older than the drawing | nothing | 3 and 4, then 8 |
| not upright in all runs | version 0.14.0? Else dart session | 3, 8 |

How weak badly sticking layers make the black dart: `checks/layers.txt`. Which pulls find that out, in which order: run sheet, section 9, steps 5 and 6.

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
| Strength | the leg's piece turns a little more in its hole; nothing else over 4 % | **the leg gets weaker at its hole:** safety 1.23 instead of 1.61 with 70 % of the load on one side (1.72 instead of 2.26 with equal load). The piece turns 12 degrees in its hole instead of 5. Hinge caps: 9 mm3 thinner than 1.2 mm, was 0. **Steps 1 to 7 still end green, step 8 stops** (added after the rehearsal) |
| Picture book, screws | word for word the same: 5 screws, 7 inserts, 2 nuts, 4 paperclips | the same |

**Green does not mean it fits.** Steps 1 to 7 look at the drawing. They were green for the fat printer too, whose tray would jam. Only step 8 knows the printer.

**Black is not grey.** The numbers come from PLA. Black nylon comes out a little different. So the first black print is the small one (the leg's piece and the leg's end), tried by hand. **Three ready files, in this order: leg with small pieces, small parts, body last** (`GOES` in `kedge/round37.py`, cut out by `ready.py`).

## 5. Bring it home

1. Ask the owner of the dart's files (dart session) to take the numbers into the `FIT` table of `kedge_v37.py`. Not `KOV_FIT` for ever: the next one who runs the chain would lose them.
2. Copy only `pack_v39` back. **The new files have the same names as the old ones.** Take the old folder `WAIT_for_the_five_sizes` away and give the new one a name with the date, for example `PRINT_black_with_your_sizes_2027_01_20`. One wrong body costs 3 h 34 of printing and 50 g.
3. Write the five numbers, the gaps and the date into a text file beside them.
4. Tell the owners of `docs/student` which file is new.

## 6. What to answer the student

> "Thank you, your numbers are good. Your printer makes the plastic about __ mm too wide. That is normal. I made the covers __ mm and the tray __ mm narrower. Now print only the first black file, the leg with the small pieces (51 minutes, dry roll). Does a small six-sided piece go into the leg by thumb, and do the two round shafts turn in the plastic dart? Yes: then the second file. Everything in it fits too? Then the body. No: tell me, do not file the black plastic yet."

Not before the hand-ins, and only when the other two gates are open (drill in the soil, `BLACK_DART_EVENINGS`).
