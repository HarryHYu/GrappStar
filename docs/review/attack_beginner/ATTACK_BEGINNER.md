# The first day, tried as a beginner

**Answer: the student gets lost before the first print, not in the building steps.** The single steps are good, clear and well drawn. The way in is not: 231 pages, no line that says "today do this", and one folder called "print now" with files that must not be printed now. `TODAY.pdf` and `SHEETS.md` (40 pages instead of 231) repair the way in. The other repairs are one line each.

**State: stops 1 to 12 and 14 to 16 are repaired in the sheets (24 Dec 2026).** Left: a ready version of the white card (stop 8, a print file) and the merged book (stop 13). `TODAY.pdf` is now in `docs/build`. The text below says how it was before.

I only read, looked, sliced and clicked. I built nothing. All printing times are CALCULATED by the slicer.

**WORST** = something dangerous, or days lost. **STOP** = the student does not know what to do. **TRIP** = loses time, finds the way.

## The five worst

| No. | What | Repair in one line |
|---|---|---|
| 2 | folder `print_now` holds files that must not be printed now | rename the folder |
| 11 | one page can be read as "one spring on plain plastic is fine" | one sentence |
| 3 | brass inserts may be 5 mm wide, all holes are drawn 4.0 | measure on day one |
| 9 | the first drill test says two different things about its battery | one text |
| 1 | no page says what to do today | `TODAY.pdf` |

## The stops, in the order I met them

| No. | | Where | What happens to me | Smallest repair |
|---|---|---|---|---|
| 1 | **WORST** | `docs/build/START_HERE.pdf` page 1 | I read two lines: "The big plate of the dart is printed. The launcher is ready to print." No verb for me. Then a table with nine files, two of them for "later", then seven thick paragraphs. The to-do list starts in the middle of page 2. I print the wrong thing or nothing. | First line of `START_HERE.md`: "**Today: read only TODAY.pdf. This page is for looking things up.**" Put `TODAY` beside it. |
| 2 | **WORST** | `kedge/pack_v38/print_now/` | The newest folder, and its name is an order. Inside: strong black parts, covers, drills. The sheet beside it, START_HERE and the test report all say: do **not** print the black parts and covers before the five sizes are in. The drills do not fit the dart I have. That is 6.5 hours and 98 g of the dearest plastic, wrong. | Rename it `WAIT_for_the_five_sizes`. The name stands in `kedge/round37.py:6`, `filepics37.py:38`, `runsheet37.py:68` and `:129`, `kedge/round10/APPLY.md:71` and `docs/test_runs/2026-12-23_dart_round10.md:11`. |
| 3 | **WORST** | `START_HERE` part 2, step 3; `base/spec/ASSUMPTIONS.md:60` | "M3 x 4 x 5" can mean 4 wide and 5 long, or 5 wide and 4 long. The project knows it. Every hole is drawn 4.0 mm. The one question that decides about all of them hides behind "count your screws". And I get two answers if it is 5: the dart sheet lets me open the hole to 4.5 mm with a drill bit, the launcher sheet says stop and send the number. | It is step 2 of `TODAY`. In both sheets the same sentence: "5 mm wide: melt nothing, send the number." Plate 1 has no insert holes and can be printed anyway. |
| 4 | STOP | `START_HERE.pdf`, all pages | Not one link can be tapped (MEASURED: 0 links in the PDF). On paper or phone I would have to type web addresses with 22 random letters. The 3D page, the best help, is only there. The offline file `base/print_sets/BUILD_IN_3D.html` is not in the project. | `docs/build/make_guide.py:795`: keep the links when the PDF is made, and add one square code for the 3D page. Add the offline file (5.4 MB, made here without error in about 3 minutes). |
| 5 | STOP | the 3D page, `base/tools/build3d_steps.py:134, 237, 246, 249, 273, 310` | "Parts from folder 1", "how: folder 4", "building sheet 4". I have no folder 4 and no sheet 4. These are the old names. The dart is "the part you're printing now", but it is printed. | "print file 1", "the measuring card sheet", "building sheet 1, the 10 minute test", "the part you have printed". |
| 6 | STOP | `HOW_TO_BUILD_1_by_hand.pdf` page 1 | It lists the plates 1 to 7 and never says that this is the wrong order. It does not name `AFTER_EACH_PLATE`. Whoever starts here prints 59 hours before a gear turns, instead of 25. | One line above the table: "Not in this order! The order is in AFTER_EACH_PLATE." |
| 7 | STOP | `START_HERE`: "Nothing has to be bought" | The things I need from the house are spread over many sheets: caliper, fine file, vaseline, soldering iron, kitchen scale, luggage scale, glasses, glove, a board 60 x 40 cm, 13 wood screws, a round stick. The two steel one-way bearings, needed for the check of plate 1, are not named in START_HERE at all. I notice on the evening I need them. | One box in `START_HERE.md` part 2: "Put these on the table first", with that list. Bearings: "two steel rings, 47 mm wide, 20 mm hole". |
| 8 | TRIP | `measuring_card.3mf` | "Every setting is inside" is true for the other files, not for this one: it holds only the shape. Start page and table row say so, but I had stopped reading. | Make a ready version and put it into `base/print_sets/ready`. Until then `TODAY` names the three settings. |
| 9 | **WORST** | first drill test: `testkit/protocols/T1_drill_bite.md:10`, `kedge/DART_PULLTEST.md:14`, `START_HERE` part 2, step 5 | T1: "the small battery pack". Pull test: "the 2S pack". START_HERE: "**never bare cells**", a small supply board at 8.0 V behind a 10 A fuse. I have two loose cells and no pack, so I hold wires on bare cells. The building pictures even show me that (step 2). The lean differs too: 45 degrees first, or about 25 first. And nobody says how the drill gets onto the motor: that is step 14 of round 2, with arm, nut, insert and paperclip. START_HERE offers it as a job for the first days, but first I must solder and set the supply board. | One text, T1. Line 10: "one drill on its arm and motor (building pictures, step 14 with the motor), the small supply board set to 8.0 V on the fused wire, never bare cells". Cut test 1a from the pull test and point to T1. Make **the stick test (T9) the first garden test**. |
| 10 | STOP | `0_measuring_card.pdf` page 2, "One small test" | On day one I should connect the open wiper motor to the big battery "through the fuse". Which wire is that, and how do I hold two bare thick ends on the motor? The phone page needs more than 40 steps before it gets there, with a check of plus and minus. | Take this test out of the photo sheet. It is already in building sheet 2, part A, test 1. Page 2 then goes into the motor envelope. |
| 11 | **WORST** | `testkit/README.md:35` | "Not possible in PLA: ... shots with 2 or 3 springs." So one spring is possible? The table above it and building sheet 1 say: **no spring at all** on plain plastic. By the project's own sum the plain fork is at its limit with one spring. | "Not possible in PLA: pulls over 4 kg, and **every shot, also with one spring**." |
| 12 | TRIP | 3D page, launcher, step 3 | "The big deck tile alone is your stand." In the good order that tile is printed last. The paper sheet offers two piles of books. | `build3d_steps.py`, step "Right side plate and rails": add "No tile yet? Two equal piles of heavy books." |
| 13 | TRIP | `AFTER_EACH_PLATE` and `HOW_TO_BUILD_1` | Two books open at once: "sheet 1, part B, steps 3 to 6 without the front rail". I lose the place every evening. | Later: one double page for each plate (`SHEETS.md`, end). |
| 14 | TRIP | `KEDGE_round10_build_in_pictures.pdf` page 1 | "Print round 10" and "building rounds 1, 2, 3" on one page, and beside it the v37 book with 91 % the same text. The sheet has to explain its own words. | Call the building rounds "first, second, third time". Put the whole folder into a closed envelope. |
| 15 | TRIP | "Send a photo", in every launcher sheet | To whom? Only the dart sheets say "in the chat". | Add "in the chat" once on page 1 of each. |
| 16 | TRIP | `DART_PULLTEST.md`, safety, against T1 | "Gloves on" here, "No gloves near a turning drill" there. Both are right, at different moments. | Pull test: "Gloves on only after the drills have stopped." |

**Where I would give up:** at stop 1, on page 1. If somebody puts plate 1 in front of me, I go on: after the first night there is a winch that works in my hand.

## Time and plastic, added up (CALCULATED by the slicer, added by me)

| What | Hours | Plastic |
|---|---|---|
| Launcher by hand, 7 plates and the soft parts | 75.8 | 2.81 kg PLA, 51 g soft |
| Motor side, 4 plates | 33.5 | 1.28 kg PLA |
| After the motor photos | 5.4 | 0.21 kg PLA |
| Strong black parts, two files | 27.0 | 0.58 kg |
| White card and the dart's soft parts | about 1.8 | 24 g PLA, 7 g soft |
| **All of it** | **about 143** | **4.32 kg PLA, 0.58 kg black, 58 g soft** |

START_HERE says 72 h, 2.8 kg, 33 h, 1.3 kg and "about 4.3 kg": right. No sheet says how long the **building** takes. A beginner plans with zero. Write the real times down on the first build.

## What I tried and found right

- **Parts.** All 16 ready files opened and counted: 78 pieces, the same names and the same volumes as the plain files beside them (15 files; the dart's soft parts have no plain twin there). The first four plates match the names in the sheets' pictures.
- **Screws.** Building sheet 1: 3 + 26 = 29 screws, 12 inserts. Sheet 2: up to 28 screws, 7 inserts. Together 57 and 19, as START_HERE says.
- **Phone, 390 pixels wide.** Launcher wiring: all 63 pages clicked through, none too wide. It does not let you put the battery in while earlier ticks are empty. That is very good. The levers' pins 21, 41 and 40 are the same as in building sheet 2. The test page: stick test opened and started, clear. The 3D page was made from the program, its first screen fits.
- **Cards.** Free zone 15 x 10 m, 1 spring first, 10 minute test: test day card, risk form and building sheet 1 agree. The emergency switch has the same name everywhere I looked.

- **Slicing.** All 12 PLA plates of the launcher sliced by me in PrusaSlicer at 100 % filling, plate size of the X2D: 4.38 kg together, each plate 1 to 3 % over the table. So the weights in the sheets are right. Its times cannot be compared, it does not know the speeds of this printer.

## What I could not check

- **Bambu Studio** is not here. PrusaSlicer 2.7.2 cannot open the ready files: it does not know this way of packing. So "open as project, change nothing" stays untested by me. I sliced the plain twins instead.
- The published web pages. I did not open them, only the files in the project.
- The later steps of the 3D page: read as text, only the first one looked at.
- The dart's wiring: not walked through, it comes long after the first garden test.
- Whether a real 17 year old stops at the same places. Give one of them `TODAY.pdf`, say nothing and watch. That is worth more than this page.
