# Wiring of dart round 11, before anybody solders it

24 Dec 2026. Round 11 as on branch helper/dart11, commit 71ce038e (its long checks were still running). Program 4.8. **Everything is read or calculated. Nothing is soldered, nothing measured on parts.** Marks: M measured, C calculated, G guessed or judged. EB = `docs/build/ELECTRONICS_BUILD.md`.

## Findings, worst first

1. **MUST, now prepared on this branch (see "The papers for round 11"). The guides still build round 10's battery bay.** EB D6 and D12, WIRING.md and the wire guide do not know the soft bridge, the soft rings and the new key. Who follows them leaves out the bridge, and round 11's contact then has nothing that presses it. The wire guide also names my older key, which does not belong to this tail cover. Repair: when round 11 is released, take its run sheet's words (`round37.py`, RUN11) into EB D6.1, D12.2, D12.4 and into `wireguide37.py`. **Until then: no cells, no round 11 frame wiring.**
2. **MUST, told to the round 11 team. The solder picture crashes, and the chain does not stop.** `boards37.py` ends with NameError for round 11, so picture, wire guide and cutting sheet are missing. A one line repair was tried and works.
3. **SHOULD. A turned round battery lead was found by nothing** when the 5 volt board is set for the first time (D3, D4). It kills the board at once. Repaired in EB D3: measure the lead alone first.
4. **SHOULD. The flat WiFi antenna stands under 1 mm (0.8, C) from pads D0 to D5.** The iron melts it. Repaired in EB D8: it goes to its place after those six joints.
5. **SHOULD. Wire 3 must let the rear plate move.** The plate now follows the cells by up to 1 mm, pushed by about 8.5 N (C). Solder that creeps up the wire makes it a stiff bar. Solder only the first 3 mm and leave a loose bow: 65 mm of wire for a 35 mm way is enough (C).
6. **SHOULD. A broken sensor wire costs 12 joints.** Wires 25 to 32 lie between the decks. To reach them, 8 joints on the upper deck and 4 drill joints come off first, beside live cells. So tug every wire of D7 before D8, and do the USB test of D8 (both sensors answer) before anything else goes on.
7. **NICE. A pinched wire was only looked for by eye** when the covers go on. Added to EB D17: one beep test after each cover.

## 1. The three lists, wire by wire

Compared by script: round 11's own list (made here with its scripts), the table in EB 4.4, the pins in the program 4.8 and WIRING.md.

| What | Result |
|---|---|
| From, to, colour, gauge of all 48 wires | no difference |
| Program pins D0 to D3, D8, D9, D4, D5 | same pads in all lists |
| D6, D7, D10 | no wire, as the program expects |
| Length | **wire 1: 35 becomes 40 mm. Wire 3: 70 becomes 65 mm.** All others stay. Wires cut for round 10 fit, only wire 1 is cut new |
| Way through the new body | all 47 wires pass at once, room for 4 times the bundle (C) |

## 2. Can he reach it, what is hot, can it be repaired

A model of an iron (6 mm barrel, 20 mm handle) was aimed at each pad on the decks from 146 directions, with the parts that are there at that step (`round11/reach.py`). A second hand needs its own way: "apart" is the largest angle between two free ways. Wires that lie there already are not in the model.

| Step, wires | Free ways, of 146 | Apart | What is near and can be harmed | Repair later |
|---|---|---|---|---|
| D5: 39 to 42, motor tabs | in the hand | | the motor's plastic back: under 2 s | motor out: leg motor downward, deploy motor upward after its 2 joints |
| D6: 1 to 8, 12, 47, 48 | in the hand: sockets and battery board hang loose | | socket plastic (plug a plug in while soldering); capacitor legs | 1 to 7: decks, clamps and cells out. **The most work.** 47, 48: tail cover off, joints on top, cup |
| D7: 9, 10, 18, 19, 25 to 32, lower deck | 134 to 146 | 149 | pads 2.5 mm apart | both decks out, 12 joints |
| D8, D9: 11, 13 to 17, 23, 24, 33 to 38, upper deck | 124 to 146 | 149 | **WiFi antenna at D0 to D5**; pads 2.5 mm apart | from above, with leg, top cover and lid off |
| D13: 39 to 42 on motor board 1 | 97 | 120 | four pads in a row, 2.5 mm apart; soft clamp 11 mm below | from above |
| D13: 8, 12 on the 5 volt board | 81 to 86 | 105 | front wall; cell skin 11 mm below | from above |
| D13: 47, 48 on the small computer | 69 to 78 | 135 | 5V, GND, 3V3 side by side, 2 to 3 wires in a pad | from above |
| D16: 43 to 46 on motor board 2 | 97 to 99 | 120 | two wires in a pad | from above |

**All 47 can be reached in the order we ask for.** No joint of D13 is live: the ON plug is out, only wire 12 is joined to the battery board. Live nearby: the battery board's pads (under tape) and the wide socket (cap on). Lay a strip of card under the upper deck's edge while you solder there: a drop of solder on a cell's skin is the one thing that would burn. The black frame stands the iron for a moment, the first plastic body (PLA) softens at about 60 degrees: **never solder in it.**

## 3. The 15 likely mistakes

"Card" is the number on `docs/build/BEFORE_THE_FIRST_BATTERY.pdf`. The last column says before which battery it is found.

| # | Mistake | What happens | What dies | Found by | Before |
|---|---|---|---|---|---|
| 1 | Strip or plate touches a cell's rim | bare cell shorted, no fuse | **can burn** | eyes: two tape rings and the soft ring; then cold after 5 minutes, D12 | ON plug, not before the cells: so the eyes count |
| 2 | ON plug in the wide socket | the same | **can burn** | try without cells, D6 | cells |
| 3 | One cell turned round | about 0 V in all | nothing yet | card 10, 11 | ON plug |
| 4 | Both cells turned round | minus on plus | 5 volt board when ON; battery board maybe at once (no data sheet) | card 10: hold the cell as it goes in, red on the button, button to the tail | cells |
| 5 | Big battery's lead or clips turned round | minus on plus | the 5 volt board, at once | volts at the lead alone D3; card 8 | big battery |
| 6 | 5 volt board not set | up to 8 V on the small computer | small computer, video sender, camera | 5.04 V alone, D4 | it is wired |
| 7 | 3V3 on the battery pad of a motor board | 8 V on the 3.3 V net | small computer and sensors | card 6; D1 | big battery |
| 8 | Motor board turned round | battery on a logic pad | that board, maybe the computer | card 1, at the pad with the printed name | big battery |
| 9 | Hair of solder on a supply | supply shorted | mostly nothing: board or battery board switches off; thin wire gets hot | card 2, 4, 5 | big battery |
| 10 | Hair between two signal pads | one motor twitches or two run | two pins of the computer, perhaps | beep of all neighbours, D10 | big battery |
| 11 | Diode turned round | runs on USB, dead on battery | nothing | card 7 | big battery |
| 12 | Capacitor turned round | gets hot, bursts | the capacitor | black wire on the striped leg, by eye, D6; beep black wire to GND, D13 | ON plug |
| 13 | Motor pair swapped, one drill swapped | turns the wrong way | nothing on the open dart; closed: gears | **no meter.** Key test on the open dart, D15, D16 | |
| 14 | Sensor's plus and minus swapped (9, 10) | page says MISSING | nothing: the sensor stands both directions | **no meter** (both sides beep). First power on the table, D11 | cells |
| 15 | Wire pinched under a cover or deck | works, later shorts at a landing | wire, at worst a cell (3, 4, 6 have no fuse) | volts again after the decks, D13; beep after each cover, D17 | ON plug |

**Order of batteries and measurements, now in EB:** big battery on the lead alone (D3), then on the decks after card 1 to 8 (D11), cells after card 9 and 10 (D12), ON plug after card 11 and 12 (D15). No battery step stands before its measurement any more. Two mistakes no meter finds (13, 14) do no harm where they are found.

## Checked and right
Pins and pads of all lists. Lengths. All wires through the new body. Solder joint of wire 2 lies outside the cell's edge (11.0 mm from the middle, the cell ends at 9.3, C), so it does not hold the cells apart. Tape rings (0.13) plus soft ring (0.4) are 0.53 thick, the button 0.72 (M): 0.19 mm left for the contact (C). With thick black tape in two layers nothing would be left: **one layer only.**

## The papers for round 11 (prepared, not released)
The first question "which body do you have?" now stands in front: ELECTRONICS_BUILD 4.0, WIRING.md, and the first page of both wire guides, with a picture. The sign from outside is the slot beside the narrow socket. Plastic body: the two small motors only, never a cell. New body: the old steps, plus N6, N7, N12 and N17 in section 4.12.

**Why not the trays for the plastic body:** eight wires (9, 10, 18, 19, 25, 27, 29, 31) run through the windows of the upper tray. The boards cannot move to new trays without unsoldering.

**My own guide, attacked once,** read as somebody who solders for the second time. Repaired:
1. The ON plug had three names. Now said once, in 4.0.
2. The key needs a joint nobody had described: cut the loop, lead it round the bar, solder, heat shrink.
3. "Push the cells and watch the volts" needs three hands beside live pins. Now for two people, or left out.
4. The motor test showed a smooth round shaft turning for one second. Now with a pen dot.
5. Wire lengths for the plastic body's four wires stood 20 pages away. Now in the step.
6. No step said how long it takes. The table in 4.0 B adds up to about 17 hours (**all guesses**: about 5 minutes a joint, with cutting, labels and test). The cells are live from D12, so D12 to D15 want three hours in one go.

Still weak: the student changes between four papers (guide, run sheet, picture sheet, card). The wire guide on the phone is the best single path; the others are for looking things up.

## Not checked
Round 11's unfinished checks. How far wires already laid hide a pad. The battery board (no data sheet). Whether the bridge's push survives cold and months. Card 6: the real value of a good board is unknown, 1 000 ohms is a guess on the safe side.
