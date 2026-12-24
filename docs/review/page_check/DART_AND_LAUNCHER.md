# Page check: dart and launcher papers

All 121 pages of 19 PDFs were looked at as pictures (90 dpi). Each point was looked up in its source, repaired there, and the changed pages were looked at again (24 December 2026; page numbers below are the old ones). File names were checked against the list of files in the repository. No long dashes were found. Page numbers are the PDF page.

Short names used below:

| Short | File |
|---|---|
| D-FILES, D-FIT, D-RUN, D-PICS, D-WIRE | `kedge/pack_v38/KEDGE_round10_` what_is_in_each_file, fit_test_sheet, run_sheet, build_in_pictures, wire_cutting_sheet |
| KEYS, BOOK1, BOOK3, MOTOR2, AFTER | `base/print_sets/` TRY_THE_KEYS_FIRST, BOOK_1, BOOK_3, HOW_TO_BUILD_2, AFTER_EACH_PLATE |
| OPEN | `base/print_sets/ready/HOW_TO_OPEN_AND_PRINT` |
| S0 to S5, S-FILES | the sheets in `base/stages/`, and `base/stages/WHAT_IS_IN_EACH_FILE` |

## The ten worst

1. D-PICS p5: "one small round battery cell" is held to the motor tabs by hand. A reader will take the dart's lithium cell, which can burn if the wires touch. Sure that it is unclear. Better: "Use one AA battery (1.5 V). Never a cell of the dart." **Done.**
2. BOOK3 p2 and S4 p6, step 5: "Stop here and go on to A shot" jumps over "The 10 minute test, once, before the first shot". Sure. Better: "Stop here. Do the 10 minute test, then go on to A shot." **Done.**
3. BOOK3 p1 and S4 p5 against MOTOR2 p9 and S5 p6: by hand the rear "jumps up by 2 cm with one spring and by 9 cm with three" and needs 2, 4, 6 kg of weight; with the motor "with one or two springs it stands by itself", 2 cm with three. Fairly sure a reader sees a contradiction. Better: add "This is only true with the motor side on, which adds weight. By hand, always weigh it down." **Done: both sheets say that this holds only by hand, and that the motor side adds weight.**
4. S-FILES p1: the 1a and 1b pictures have no small keys and every letter is shifted against S1 p1 (A is "the block" here, "the small keys" there). The print file does hold two keys. Sure. Better: make the pictures and letters again from today's files. **Done.**
5. `kedge/pack_v38/`: copies of the three WAIT files also lie outside the folder `WAIT_for_the_five_sizes` (2_dart_drills_PLA, 4_dart_real_black_parts, 5_dart_real_covers), so they can be printed by mistake. No paper names them. Sure (same file content). Better: keep them only in the WAIT folder. **Done: they lie only in the WAIT folder now.**
6. D-PICS p4 against D-RUN p2: insert 5 mm wide. One says "melt nothing in, send the number", the other also allows "open the holes to 4.5 with a drill bit". Sure. Better: the same rule in both. **Done.**
7. D-RUN p7, deck picture: XIAO pad "5V: 15, 16, 47". Wire 15 ends on the diode, not on the pad. Wired as drawn, the diode could be bridged. Fairly sure. Better: "5V: 16, 47" and draw the diode with wire 15. **Done.**
8. D-RUN p4 and D-PICS p7: "under 7.4 V: charge first", but no dart paper says how to charge, or that the bare 3-pin socket is the cells with no fuse. Sure. Better: "Charge only as in docs/build/ELECTRONICS_BUILD section 4.10. The bare ends of the lead are the cells." **Done.**
9. MOTOR2 p5 and S5 p1 say "no shot without the dart or the dummy tied to the line". BOOK3 and S4 never tie the dummy for the shots by hand. Fairly sure. Better: say in BOOK3 and S4 "By hand the dummy flies without a line" or tell how to tie it. **Done: by hand the dummy flies without a line, with the motor always tied. Both books say it.**
10. The same launcher parts have two sets of papers and print files (`base/print_sets/` with BOOK_1, HOW_TO_BUILD_2, BOOK_3 and `base/stages/` with stages 0 to 5). Neither says which one to follow. Fairly sure. Better: one line on the first page of each: "Use this set. The other set is old" (or the other way round). **Done: build from base/print_sets, use base/stages only to test one piece or print one part again. The first page of each says so.**

## Dart

- D-FILES p1: "The number in front of the name is the order", but the round10 files have no number. Sure. Better: give the order in words. **Done.**
- D-FILES p3: the labels in the big plate picture are very small and touch each other. Fairly sure. Better: full page width, fewer labels per picture. **Done.**
- D-FIT p1: the table lists two files, not `1_dart_fit_test_socket_piece_only_PLA`, which D-FILES p1 names. Sure. Better: add a row "only if printed before 23 December". **Done.**
- D-FIT p1: the notches that give the size cannot be seen in the plate picture. Fairly sure. Better: one close-up of 1, 2 and 3 notches. **Done: close-up of one, two and three notches.**
- D-FIT p3: "220 C" and no burn warning for the iron. Sure about the missing warning. Better: "220 °C. The iron burns: hold only the handle, open a window." **Done.**
- D-FIT p3: "has no play". A beginner may read it wrongly. Fairly sure. Better: "does not wiggle". **Done.**
- D-WIRE p1 to 4: the from/to text under each strip is very small. Fairly sure. Better: larger type, there is room. **Done.**
- D-WIRE p1: "front motor driver", "rear motor driver"; D-RUN calls them DRV#1 and DRV#2 and never says which is front. Sure. Better: "front motor driver (DRV#1)" once on each sheet. **Done.**
- D-RUN p1: "160 long" has no unit; "hinged at x 50" means nothing to the reader. Sure. Better: "160 mm long"; leave the coordinate out. **Done.**
- D-RUN p2: "Tow line (1.2 Dyneema)" has no length or amount. Sure. Better: give the metres. **Done.**
- D-RUN p2: "That is all the hardware ... Nothing else is bought" after a list with sockets, springs and boards. Sure. Better: "These are all the screws, inserts and nuts." **Done.**
- D-RUN p3, step 4.3: hacksaw or cutting disc with no eye protection. Sure. Better: "Safety glasses on." **Done.**
- D-RUN p3, step 4.5: the printed loop plug key (`on_key_x3_PLA.3mf`) is in no print list or parts list. Sure. Better: add it to the print table on p11 and to D-FILES. **Done.**
- D-RUN p4, step 4.7: "the fix sheet" is not named. Sure. Better: "docs/review/attack_wiring/plug_key/FIX_SHEET.pdf". **Done.**
- D-RUN p4, step 4.12 and p10: "tap key 1", "Type z" before it says where to type. Fairly sure. Better: "in the Serial Monitor window on the computer, type 1". **Done.**
- D-RUN p6, section 5, steps 8: joints are unsoldered while the cells are still in; the tape over the live pads comes only in step 9. Fairly sure. Better: move "tape over the 3-pin socket and the battery board's pads" to step 1. **Done.**
- D-RUN p6: the last picture is small, has no words and no caption. Sure. Better: larger with a caption, or leave it out. **Done.**
- D-RUN p10, section 8 item 2: "the 12 V battery with its fuse" where step 4.6 says "bench supply". Not sure it is meant to differ. Better: one name. **Done.**
- D-RUN p10, section 9: drills turn with the sharp threads, one is held in the hand (item 7), with no warning there. Sure. Better: "Keep fingers, hair and sleeves away from a turning drill. Glove on." **Done.**
- D-RUN p10, item 8: "DART_PULLTEST.md in the docs folder". It is `kedge/DART_PULLTEST.md`. Sure. **Done.**
- D-RUN p11: "body, leg and both covers need an 8 mm brim" but the table says "righting leg ... brim 5 mm" (p12). Sure. Better: one number. **Done.**
- D-RUN p12, leg: "PPA-CF since snap the supports under the pad ends off sideways" is not a sentence. Sure. Better: "Snap the supports under the pad ends off sideways." **Done.**
- D-RUN p11 and 12: "1417 mm2 of short bridges ... NOTHING REACHES 31 mm2 inside" cannot be understood. Sure. Better: leave the areas out. **Done.**
- D-RUN p11: total 136 g, the four rows give 135 g. Sure, not important. **Done: 135 g, the sum of the rows.**
- D-PICS p1: "First and second build are for the first plastic dart", but the first build pictures and the big plate show the new round 10 body. Fairly sure. Better: say which printed body the first build uses. **Done.**
- D-PICS p4: no burn warning, "220 C". Sure. **Done.**
- D-PICS p5: "Tabs: cut" comes before "Gauge ... If not: stop, cut nothing". Fairly sure. Better: "cut no shaft". **Done.**
- D-PICS p7, step 7: cells go in with no line "loop plug out, bench supply away". Sure. Better: add it in bold. **Done.**
- D-PICS p10: corner test "in every build: swing the arm by hand", then "never swing them by hand" for builds two and three. Sure. Better: "First build: by hand. Third build: by the motor. Second build: skip." **Done.**
- D-PICS p12, rope picture: "in here (the left hole)" points to the right side of the picture. Fairly sure it confuses. Better: add "nose at the top, so the dart's left is on the right here". **Done.**
- D-PICS p12: "tie the rope to itself" names no knot; D-RUN says bowline. Sure. Better: "tie a loop knot that does not slip (bowline)". **Done.**
- D-PICS p16: "Taking it apart again" never says to pull the loop plug first in the third build. Fairly sure. Better: "Third build: loop plug out first, then D-RUN section 5." **Done.**

## Launcher, print_sets

- KEYS p1, AFTER p1, BOOK1: the same rim is called "skirt" and "brim"; in the slicer "skirt" is something else. Sure. Better: "brim" everywhere. **Done.**
- KEYS p1: the labels on the two bearing pictures are very small (also S1 p2, S4 p3). Sure. Better: three times larger. **Done: larger on all three sheets.**
- OPEN p1: "the page BLACK_PLASTIC" with no folder. Sure. Better: "docs/next_version/faster_print/BLACK_PLASTIC.pdf". **Done.**
- OPEN p1: "AMS" is not explained. Fairly sure. Better: "AMS (the box that feeds the rolls)". **Done.**
- BOOK1 p3: "your photo of the five things" is explained nowhere in the book. Sure. Better: name the five things or the page that does. **Done.**
- BOOK1 p17 and p19: the labels in the small pictures cannot be read. Sure. Better: larger pictures. **Done: larger letters.**
- BOOK1 p18: "It does not go under" (card) and "Up to 2 mm is fine". Fairly sure. Better: "Must: gap under 2 mm". **Done: "A little is fine. 2 mm: print it again."**
- BOOK1 p19: "The next book" is BOOK_3; MOTOR2 is never named and there is no BOOK_2. Fairly sure. Better: "Next: HOW_TO_BUILD_2 (motor) or BOOK_3 (springs)". **Done.**
- BOOK1 p15: iron "220 C", no burn warning (also S4 p3 and p6, BOOK3 p2). Sure. **Done.**
- BOOK3 p1: "1 m of the thin line" but each spring needs "about 60 cm" (p2), so three need 1.8 m. Sure. Better: "2 m". **Done.**
- BOOK3 p1 and p3 (S4 p5 to p7): labels in the red bar and spring pictures are very small; p3 is one small picture on an empty page. Sure. Better: full width. **Done.**
- BOOK3 p2: "a pin (17)" and "18 red safety bar": the numbers belong to no list in this book. Sure. Better: "a spring pin". **Done.**
- MOTOR2 p1: the plate pictures' labels cannot be read (also AFTER p1, p2, p4). Sure. Better: one picture per row. **Done.**
- MOTOR2 p1 against S1 p3: 19 inserts here, 27 (or 20) there, with no word why. Fairly sure. Better: "19 in the finished launcher; buy 27". **Done: the sheet says why it is 19 or 27.**
- MOTOR2 p3 step 5 (S2 p3): drilling the white wheel, no safety glasses. Sure. **Done.**
- MOTOR2 p5 (S5 p1): "only the person at the crank is beside it", but p8 says crank and extension stay off with the motor. Fairly sure. Better: "only the adult who gives the command, behind a board". **Done.**
- MOTOR2 p10 (S5 p6): `{"id":4,"cmd":"jog",...}`, `clear`, `cock`, `fire` with no word where to type them. Fairly sure. Better: "type this in the Serial Monitor, then press Enter". **Done.**
- MOTOR2 p10, "It is drawn", step 2 (S5 p6 and 7): many yes/no cases in one paragraph, hard to follow in an emergency. Fairly sure. Better: one question per line with its answer. **Done: a table, one question a line, and the whole emergency list on one page.**

## Launcher, stages

- S0 p1: "The motor may not cover the four big holes" can be read as "perhaps does not". Fairly sure. Better: "must not". **Done.**
- S0 p2: "building sheet 2" is not a file name. Sure. Better: "the Stage 2 sheet". **Done.**
- S1 p1, S2 p2 and p3, S3 p1: letters in the plate pictures are very small. Fairly sure. Better: larger pictures. **Done: larger letters.**
- S4 p6: "the winch's shaft and collar (shafts and gears of the motor side are on the same plates)". In the stage files they are in 3d and 2e, not in 4h. Fairly sure. Better: "also print 3d and 2e". **Done.**
- S-FILES p1: says one picture for each print file, but the measuring card has none. Sure. **Done.**
- S-FILES p1 to 6 against the stage sheets: times and weights differ (1a 4 h 10, 122 g / 4 h 20, 124 g; 1b 2 h, 45 g / 2 h 15, 47 g; 3b 151 g / 150 g; 4f 461 g / 462 g; 4h 19 h 5 / 19 h 15). Sure. Better: make both from one source. **Done: both read the same slices now.**
- S-FILES p2: 2c has no "wait for the photos", S2 p2 says to wait. Sure. Better: add "Only after the photos of the motor". **Done.**
