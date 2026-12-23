# Page check of docs/build/GrappStar_Build_Guide.pdf

All 103 pages were looked at as pictures (90 dpi). Nothing was repaired. Page = PDF page number.
No long dash was found, and no named file is missing (the only unknown names are files that the programs write later).
`src/` below means `docs/build/src/`. The words in "find" are to grep in the source.

One line per fault: page | what is wrong | how sure | say it better | source (find).

## Danger

- 17 (against 31, 34, 35) | Print table: 4f PLA parts are "for the tests up to one spring", 4h strong parts "before the second spring". Pages 31 to 35 say NO spring on the PLA parts; the first spring needs the strong ones. | sure | "4f: tests WITHOUT springs. 4h: before the FIRST spring." | docs/build/make_guide.py ("for the tests up to one spring")
- 8, 46, 103 (against 47, 52, 68) | Four battery ranges for the dart: meter "7.2 to 8.4 V" (p8); "must read 6.8 to 8.4" and "under 7.4: charge first" in one line (p46); "6.0 to 8.4 V in use" (glossary). | sure | "7.4 to 8.4 V before you plug in. Lower: charge first." | src/02_safety.md ("7.2 to 8.4"); firmware/dart/WIRING.md and BENCH_TEST.md ("Under 7.4"); src/16_glossary.md and make_guide.py ("6.0 to 8.4")
- 86, 91 (against 42) | Freeing the drum: p42 says the 800 ms jog "not longer and not twice, or the gear takes the sled"; p86 and p91 say "still stiff: once more with 300". On p86 springs are on and the launcher is empty. | fairly sure | One rule in all three places, with what to watch. | firmware/base/CALIBRATION.md and BENCH_TEST.md ("once more with"); base/tools/stages.py ("Not longer and not twice")
- 16 | The strong black dart parts and files 4 and 5 are listed with no warning; page 3 says "do not print the strong black dart yet". | sure | Put "Not yet, see Start here" above the list. | src/04_printing.md and make_guide.py ("Dart part")
- 98 | "If it cannot fire: the manual unload in section 2". Section 2 has two lines that leave out taking the filament bits out; the steps are on pages 42 and 43. | sure | "...the steps in section 5, 'It is drawn and the motor does not run any more'." | src/13_troubleshooting.md ("manual unload")

## Contradictions

- 16 (against 2, 3) | "The 3MF files carry only the shapes: set the material and these settings" against "Open as project, change nothing, every setting is inside". | sure | Say which files are which. | src/04_printing.md ("carry only"); base/tools/ready_to_print.py ("every setting is inside")
- 7, 44 (against 3, 93) | The order of work starts with the dart's fit test; "Start here" and step A1 say it was skipped. | sure | "Dart fit test: only if parts did not fit." | src/01_system.md ("The two fit tests"); src/06_dart.md ("Print the two fit test")
- 6, 16 (against 44) | Dart run sheet and print files: "kedge/pack_v37" here, "kedge/pack_v38/KEDGE_round10_run_sheet.pdf" there. Two run sheets exist. | sure | Name one run sheet. | docs/build/START_HERE.md ("kedge/pack_v37"); make_guide.py
- 7 | "START_HERE.pdf is the same thing on two pages": it has four. | sure | "the same thing, shorter". | src/01_system.md ("same thing on two pages")
- 36, 42, 91 | How far it should fly: 1.8 / 3.9 / 5.4 m, then 1.6 / 3.4 / 4.7 m, then 1.7 / 3.5 / 4.8 m, with no reason given. | sure they differ | Say what differs (dummy, dart, where measured from) or use one row. | base/tools/stages.py ("Should fly"); firmware/base/BENCH_TEST.md
- 79 (against 94, 95) | Pull allowed when the dart is close: 40 N from 2.3 m, or 40 N only inside 1.9 m as the limit; two springs 25, 27 or 30 N. | fairly sure | One small table. | jetson/README.md ("40 N only"); base/out/d51/physics/RANGE_NOTE.md
- 19 (against 19, 20) | Stage table: stage 0 needs "30 seconds on the battery"; its text has no power step and says unplug the motor. | fairly sure | Motor column: "no". | src/05_base_assembly.md ("30 seconds on")
- 67, 79 (against 7, 90) | The draw takes "about 25" or "24" small steps. | sure | "24". | firmware/base/README.md and jetson/README.md ("25 small steps")
- 46 | "Step B6" (dart SLP pad) stands alone with no B1 to B5, and B6 in the electronics guide is a different step (the 100 k at the B+ screw). | sure | Call it "D1, the SLP pad". | firmware/dart/WIRING.md ("Step B6")

## Cut off, unreadable, broken layout

- 61 | The whole-system diagram is sideways and its text cannot be read on paper. | sure | Full landscape page, fewer boxes. | src/07_electronics.md ("system_electrical.png")
- 48 | Dart wiring diagram sideways and very small. | fairly sure | Landscape page. | docs/build/electronics/dart_v37.dot
- 90 | Table A runs out past the page margins, to the paper edge. | sure | Narrower "Do" column; put the JSON lines on their own rows. | firmware/base/BENCH_TEST.md ("A. No springs, no line")
- 22 | "Write down" table: the answer choices sit in the column headed "one dot". | sure | Own column "answer". | base/tools/stages.py ("Write down")
- 8 | "Stopping: 1." runs inside the line, then 2. and 3. break wrongly. | sure | Three numbered lines. | src/02_safety.md ("Stopping (the same everywhere)")
- 71 to 83 | The Jetson text brings its own headings 0 to 13, so there are two sections "10", "11", "12", "13". A stray "---" on page 72. | sure | Number them 9.0 to 9.13. | jetson/README.md ("## 10. Troubleshooting")
- 11, 96 | A heading and one or two lines, then an empty page; the table starts overleaf. | sure | Start the table under its heading. | src/03_parts.md ("Every printed part"); src/13_troubleshooting.md
- 16, 17 | Column header breaks into "Gram / s". | sure | "g". | make_guide.py ("Grams")

## Words a beginner cannot know

- 49 to 51 | Cut list column "route": codes such as "sprg > win_fL > bms_f". | sure | Leave the column out of the guide. | kedge/wires37.py ("\"route\""), shown by src/06_dart.md ("@csv")
- 95 | Engineering notes pasted whole: MPa, "T_dart = 16.6 x (27 / r_pack)...", "state D55". | sure | Keep the small table, leave the rest in the file. | base/out/d51/physics/RANGE_NOTE.md
- 16 | "NOTHING REACHES 31 mm2 inside", "ledges the printer spans". | sure | "no action needed", or leave out. | kedge/pack37.py ("NOTHING REACHES")
- 12 to 14 | Parts list: "m2.5", "SW_INDEX cam", "d26 stub", "(D69)", "FOLLOWS THE MOTOR". | sure | Plain names; drop decision numbers. | base/out/d51/BOM.md ("D69")
- 57, 67, 70, 82 to 84 | Programmer material (test harness, simulator, file map, vision statistics) in the middle of the build. | fairly sure | Move to the READMEs only. | firmware/dart/README.md and BENCH_TEST.md; jetson/README.md ("## 13")
- 90 | A beginner is sent to "docs/build/src/13_troubleshooting.md", a source file. | sure | "section 13 of the guide". | firmware/base/BENCH_TEST.md ("docs/build/src/13")

## Pictures against text

No picture was found that shows something else than its text says.
