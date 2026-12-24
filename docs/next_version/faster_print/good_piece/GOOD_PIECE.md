# Is this piece good? Ten seconds each

Made by `page.py`, change nothing here by hand. One page to print or send: [GOOD_PIECE.pdf](GOOD_PIECE.pdf). For files 01a, 02 and 03.

The plate is cold, glasses on, the thin rim is off in small bits. **Look first, then press.** Press means: fingers hold both ends, both thumbs in the middle, firmly, not with your weight, never over the knee.

## Normal, leave it

- Fine threads like hair, also in the hole of the head. Pull them off.
- **One line that runs along the piece, from the thick end to the point.** There every layer begins. A slight ridge is fine.
- Very fine rings all the way up: the layers.
- A rough underside. On the long screw that is the side of the thread that looks to the thick end.
- A small blob on the very tip. A small edge of the rim. A foot that is a little bent.

## A fault, always

**A line AROUND the piece in which your fingernail catches, a white line, a crack, a gap, a step sideways.** Print that one again. Never glue it.

## Piece by piece

| Piece | Belongs there | Press here | It must | It must not | Then |
|---|---|---|---|---|---|
| **Thick stick** | Hole with a pointed end. Two lines around it that we drew: the ring under the groove, one more near the point | Thumbs in the middle. Then the screwdriver (up to 8 mm) through the hole in the head | Not give at all. The screwdriver slides through by hand | Crackle, show a white line, open a gap | Print that one again |
| **Long screw** | No thread on the first centimetre under the groove. Rough on one side of the thread | Thumbs in the middle. Screwdriver through the head. Then a thumbnail along the thread, from the head to the point | Not give at all. The thread runs on without a gap, about 7 times round | Crackle, show a white line between two turns | Only the tip gone? File it sharp and write it down. Broken in the thread? Print that one again |
| **Middle stick** | Groove, one drawn ring under it, no second one | Thumbs in the middle. Screwdriver through the head. Hold it beside the bare part of the long screw | Not give at all. As thick as the screw without its thread | Crackle, show a white line at the hole in the head | Print that one again |
| **Small red screw** | Flat and rough on the side it lay on. The thread is cut off there. Little stubs of the thin stand | Break the thin stand off, file the point sharp. Then only two fingers, softly, in the middle | Spring back. The round neck is smooth, the loop of the line turns in it | Stay bent, turn white. Then print it again | Stubs: cut or file them off |
| **Hand key** | Roof of the slot a little rough | Slide the head of the red screw into the slot, by hand | Go in by hand and slide out again. Both small holes open: the hook of the scale goes in | Need a hammer | Too tight? Scrape the slot flat with a knife, away from your fingers |
| **White card** | A frame with one side open. Thin, it bends easily. No rim | Lay it on a table, touch each corner. Then hold it against the light | Lie flat. All holes open, the four big ones in the corners round | Rock, have a corner bent up | Threads in a hole: pick them out. A corner stays up? Print it again |

**Full or hollow? You cannot see it.** Put the three garden pieces and the key into a pot of water. **It sinks: full. It floats: nearly hollow, do not use it.** Dry it. Calculated, not tried.

## The evening before the garden: three faults

| What | What it does to the pull | How to find it |
|---|---|---|
| **A line around, a crack or a step, about in the middle** | 3 to 4 cm under the ground the pull bends the piece most. There it breaks in one jump. A good long screw should hold 39 to 60 kg. If the layers hold only a quarter, about 10 kg, a tenth: about 4 kg. Then the kilos are the plastic's, not the ground's. The round does not count. No spare left: the day is over. | Look all round, press with both thumbs |
| **The hole in the head is closed** | Without the screwdriver nobody turns the long screw in, and a round without it is not whole. The sticks go in, but they are hard to get out. | Push the screwdriver through all three. Threads inside: pull them out. No force, the head cracks |
| **Nearly hollow inside** | Looks the same. The long screw should then break at about 13 to 20 kg, around its stop number 15. In soft ground you would not notice. | The pot of water |

**Smaller than they look:**

- **A point 5 mm shorter:** about 6 % less pull. The whole point gone: about a quarter less.
- **One turn of the thread missing:** 3 to 4 % less. Write it down, use the better screw.

**Not a fault of the print, but as bad as one: the cord in the wrong place.** For a level pull it lies in the smooth groove, never through the hole in the head: that alone takes 13 to 14 % away, and the screw should beat the middle stick only by about 20 %.

Nothing here has been printed, pressed or pulled yet. Shapes: from the print files. Kilos and percent: calculated. "Normal" is common experience with this plastic. Your thumbs load the piece about a fifth as much as 15 kg in the garden: they find a very bad layer, they do not prove a good one.

## Where the numbers come from

`faults.py` writes [faults.json](faults.json): the pull with the soil sums of `anchor_tests/predict.py` (three soils, two formulas), the kilos with `anchor_tests/hands/hands.py` (guessed: the plastic breaks at 25 MPa across the layers; first number: the push of the ground grows with depth, second: it is even). Two printed walls of 0.42 mm count for "nearly hollow", its filling does not. Water: plastic laid down by the real program, divided by the size of the piece: thick stick 1.21 full, 0.38 hollow, middle stick 1.21 full, 0.45 hollow, long screw 1.2 full, 0.47 hollow, red screw 1.19 full, 0.72 hollow, key 1.21 full, 0.57 hollow. Over 1 sinks.

**There is no hole for the cord.** The hole in the head is for the screwdriver. Only the pulls straight up (rounds 13 to 15) use it for the cord. Until 24 December our own picture sheet called it "the hole for the rope"; that is corrected. A step sideways of 1 mm leaves 82% of the bending strength, 2 mm 67%, if the layers there stick as well as elsewhere, and nobody knows that.
