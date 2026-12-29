# The classroom set

The whole idea on a table: **a rover pulls itself towards an anchor.** Indoors the anchor stands in table salt, or rice; no dry sand. A hand winch, no motor, no spring, nothing is thrown.

**Nothing of it is printed or tried yet.** The files are drawn by a program, checked by it and sliced with PrusaSlicer. All forces below are by our sums.

![the rover, high line](pictures/rover_high.webp)

| Paper | |
|---|---|
| **A teacher starts here** | [start_here.pdf](start_here.pdf): three lessons, copies, shopping list for 30 students |
| For the table | [classroom_sheet.pdf](classroom_sheet.pdf), one page: "Which anchor holds most?", 3 anchors, 3 tries, three tricks |
| For building | [how_it_goes_together.pdf](how_it_goes_together.pdf), one page, five pictures and the click |
| The fourth anchor | [draw_your_own_card.pdf](draw_your_own_card.pdf) (two cards on a page) and [draw_your_own.scad](draw_your_own.scad) |
| For the teacher | [teacher_answers.pdf](teacher_answers.pdf), half a page |
| A whole lesson | [lesson_45_minutes.pdf](lesson_45_minutes.pdf), minute by minute, and [the students' page](lesson_student_page.pdf); the numbers checked by `lesson_check.py` |

## Print

**Every plate file carries its settings** (PLA): the **rover 3 walls and 20 % infill**, the **anchors 100 %** (their shape and weight stay the same for everybody). Times and grams are PrusaSlicer's estimate (`slices.json`), not Bambu Studio's.

| File | What | Time | Grams |
|---|---|---|---|
| `plate_draft_all.3mf` (a school: all nine, 0.28 mm) | 1 set | **3 h 26** | 122 |
| | 8 sets | 27 h | 1.0 kg |
| | 30 sets | 103 h | 3.7 kg |
| `plate_1_rover.3mf` (0.2 mm) | rover | 3 h 40 | 71 |
| `plate_2_anchors.3mf` (0.2 mm) | three anchors | 2 h 04 | 52 |

The school figure is the rover parts and the anchors sliced apart and added (the plate sets the rover parts lighter one by one; not checked in Bambu Studio). Changing plates is not counted. That the rover is strong enough at 20 % is judged from the shape (3 walls fill most of every bar, plate and shaft), **not tested**.

The fourth anchor is printed by itself: draw it, save the STL, print it standing on the knob. `stl/anchor_yours_example.stl` is the example in the template.

## Put the rover together

![step 1](pictures/step_1.webp)

1. Lay the side plate with the bars flat, bars up. Slide the catch onto its bar. Either way round works.
2. Press the other side plate on, at both ends, until it clicks.
3. Swing the catch over to the front. Press the winch down into the middle slots, hand wheel outside the plate that carries the bars.
4. Swing the catch back onto the teeth. Press the two wheel pairs up into the slots underneath.
5. Tie the thread through the hole in the drum. Turn the wheel so that the thread winds on from the top.

## Attacked like a class of thirty

| What a kid does | What we changed | Still possible |
|---|---|---|
| Forces the wheel against the catch | Shaft 11 mm where it carries the twist (was 8), teeth 3 mm deep, the catch's bar 6.4 mm and close to a plate | With a tool anything breaks |
| Drops it from the table | All bars 7 mm (was 6), pegs 5.2 mm (was 4), wheel axles 9 mm (was 7), wider mast | The click may open, or a wheel pair or the winch pops out; press it back. The mast is the thinnest place to watch |
| Winch in the wrong way round | Its two ends differ (11 and 8 mm): it does not go in | nothing |
| Wheels or axle the wrong way round | Both ends are the same | nothing |
| Catch on the wrong way round | It reaches the teeth either way | nothing |
| Plates mixed up | Bars only fit holes, and only one way | nothing |

**The 32 mm ring:** a program turns every loose part in all directions and finds the smallest ring it would pass (`check.json`).
All are over 32 mm; the closest is the catch at 33.3 mm. Wheels are 35 mm, the hand wheel and the knobs 36 mm, the catch is as wide as the rover inside.

**Age: meant for students of 12 and older, not a toy for children under three** (a snapped bar, axle, shaft or mast tip can be a small part; not tested to any toy standard). The thread is 1 m long.

## Will a class see the winner?

![the spread before and after](pictures/spread.webp)

`anchor_sim.py` plays 20 000 classes of 6 groups with 3 tries (`anchor_sim.txt`). **All spreads of the hands are our assumptions.** With them, depth, filling and saying "now it has given way" make the numbers jump most; a tape flag, stir-level-tap and a toothpick each cut that by about half or more. The plate is top in at least 5 of 6 groups in 94 of 100 classes before and 100 after; in all 6 groups in 65 before and 99 after. If the real plate holds only 1.3 times the screw, 5 of 6 falls to 82.

## A contest

[contest.md](contest.md): "draw your own anchor" with the same 48 squares of card for everyone, simulated under four rules.

## The class table on a phone

[results.html](results.html), one offline file: each group types anchor, weight, soil or salt and ten pulls, and copies one text; the teacher pastes all texts in and gets the table (best hold per gram first) and a chart to print. It flags typing faults and keeps no names; nothing leaves the phone. Tried with eight made-up groups only.

## No printer

The same lesson with a rover from card: page 3 of the lesson, cutting sheet [no_printer_sheet.pdf](no_printer_sheet.pdf) (A4, print at 100 %, two groups). `no_printer.py` draws it and plays the measurements through (`no_printer_check.txt`). By our sums only; nobody has built one.

## Every part

![every part](pictures/every_part.webp)

![the four anchors](pictures/anchors.webp)

![the rover, low line](pictures/rover_low.webp)

## The sums behind the sheet

- Rover about 70 g as sliced (**weigh yours**), its middle of weight about 34 mm behind the front axle (front wheels at the book).
- The body turns about the front axle. The back lifts when pull x (distance of the line from the axle) is more than weight x 35 mm.
- Rover on the table, the thread over the table edge to the cup, 15 cm ahead. High line: about 75 mm from the axle, so **about 33 g**. Low line: about 1 cm, so **about 205 g**.
- Anchors, 45 mm deep in table salt, pulled sideways about 35 mm over the sand (Broms' sum for a short pile): flat plate 34 mm **about 85 g**, screw 16 mm **about 40 g**, peg 10 mm **about 25 g** (rice: two thirds). Half or double would not surprise us.

## Not checked

Nothing is printed. That the clicks are neither too stiff nor too loose, that the catch slides and falls freely, that the hand wheel is easy to turn, that the rover holds the pull and survives a fall: only a print tells.

## Run it again

    python make.py                        # check.json, stl/, the .3mf   (manifold3d trimesh numpy scipy lxml networkx, openscad)
    python draft.py                       # slices.json                  (prusa-slicer)
    python make.py --dump parts.npz       # then, with a Python that has Blender:  python render.py parts.npz TMPDIR
    python pictures.py TMPDIR             # pictures/*.webp
    python lesson_check.py                # lesson_check.txt
    python no_printer.py                  # the cutting sheet and its sums
    python anchor_sim.py                  # pictures/spread.webp, anchor_sim.txt
    python contest_sim.py                 # contest_sim.txt
    python sheet.py                       # the other .pdf                (reportlab, pillow, Liberation Sans)
