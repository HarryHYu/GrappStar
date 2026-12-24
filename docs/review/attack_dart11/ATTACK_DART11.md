# Attack on dart round 11: soft collar, hard seat, soft bridge, key of the ON plug

24 December 2026. MEASURED = on the final shapes (`kedge/out39`; key and collar compared with the print files: the same), CALCULATED, GUESSED as marked. **Nothing is printed or tested.** Programs and results: `evidence/`. Only papers were changed, no shape.

Places 6 to 10 of `docs/review/attack_launcher/PLAN_DART11.md` (drill sleeve, rope post, arms, leg, nose and covers) are in the second part below.

## Faults, worst first

| | Fault | What happens | Hurt? | Noticed? | Repair |
|---|---|---|---|---|---|
| **MUST 1** | **The papers told the two bodies apart by the slot in the tail cover. The small plate prints a cover WITH the slot, and its sheet says: put it on your plastic dart.** The file `3_dart_test_build_PLA` has the slot too | `ELECTRONICS_BUILD` 4.0, `WIRING`, the wire guide and the help page then call the plastic dart "new body" and lead on to the battery cells | **yes, possible:** a cell in a body that opens its contact at a landing and where cells need force | no | **done:** the plastic decides (strong black body or not), the slot proves nothing. Said in all four papers and on the small plate's sheet |
| **MUST 2** | **The key's finger is thin: 1.2 mm, 7 mm long. About 5 N (500 g) sideways breaks it** (CALCULATED) | In its own socket the broken key works as before. At the charge socket, turned over, it now goes in: to 2.75 mm from the end with the tail cover on (the pins can touch), all the way with the cover off (MEASURED). The plug then shorts a bare cell with no fuse | **yes:** burn, fire | **no**, the dart switches on as always | **done:** look at the finger every time, broken = print a new one, print the key twice. Shape: see below |
| **MUST 3** | Run sheet and picture sheet did not say "never a cell in the plastic body" at the step where the cells go in. The file list showed the whole new dart in PLA without a word | somebody with a PLA body goes on | yes, possible | no | **done** in all three, and a test now watches the sentences |
| **SHOULD 4** | **The test for the soft bridge can not see a tired bridge.** Push the cell 0.5 mm, it comes back: before the clamps are in it also comes back with no squeeze left | Drawn squeeze 1.0 mm, 0.3 is needed (the team's own landing model). GUESSED: soft plastic stays 0.3 to 0.5 flat. That alone is fine (0.7 to 0.5 left). With walls 0.2 off and a thin plate 0.1 is left: the contact opens in 47 of 162 landings, the dart restarts and does not anchor | no | only as a dart that does nothing | **done:** measure the bridge alone after every 10 changes: new 3.5 mm, under 3.1 a new one |
| **SHOULD 5** | **"Close to 0 V: a cell is in backwards" is only half.** The hole of the collar may print too small, or the spring's end is wider than 6 mm | the spring touches nothing, also 0 V. The student turns a cell that was right | no, tape and ring are still there | yes, but misread | **done:** the second cause is named |
| **SHOULD 6** | Both cells 0.5 mm longer | The bridge would need 2.0 mm of squeeze, its legs are flat after 1.8: cell 2 does not go down. One cell 0.5 longer: goes in (1.5) | only with force or a tool | yes | **done:** thumb only, stop, send the length. And: a steel caliper across both ends of a cell is a short |
| NICE 7 | Button width was never measured. The collar keeps the spring's metal 0.5 mm from the rim if the rim begins 8 mm wide. With a hole 0.8 too big 0.1 mm is left. If the rim begins at 7 mm: 0.0, and with that big hole it can touch | only with the cell backwards AND its tape AND its ring missing | then yes | cell gets warm | measure button and rim on a photo beside a ruler, before the black print |

## Attacks that failed (the design held)

- **Collar put in the wrong way:** six ways tried. Only the right one goes down; the others stop 5 to 11 mm too high, the cell can not sit. Noticed.
- **Collar forgotten:** no harm with the cell the right way round. Backwards, tape and soft ring still cover the rim, and the spring's wide coils lie behind its thin end. Nobody notices that it is missing, but three more mistakes are needed.
- **Spring in backwards, wide end to the cell:** the collar stops the wide end. 0 V, no short.
- **Collar badly printed or crooked:** 0.2 a side too fat goes in. 0.4 too fat has to be squeezed in and stands 0.35 mm in front of the wall: the bridge takes that up.
- **Cell backwards with print errors of 0.4:** no short, as long as the rim begins 8 mm wide (0.13 mm left) or tape or ring is on.
- **Key 0.4 a side too thin:** still stops at the mouth of the charge socket (5.0 mm out, turned over 7.25). The team's own test used a plug without holes: with the cover off that plug would have stopped on the pins without any key. Repeated with holes: the whole key holds, their result stands.
- **Key too fat:** goes in by hand up to 0.2 a side, at 0.3 the file is needed, as the sheet says.
- **Broken finger left in the slot:** it is loose and can move 12 mm inward, so it does not stop the next key. Shake it out.
- **Bridge 0.5 flat, or walls 0.4 off:** 0.5 to 0.6 of squeeze left, enough.

## For the owner of the shapes (`helper/dart11`)

1. **Key, `kedge/round11/shapes.py`, `key()`:** a thicker foot for the finger, add `bx(156.5, 157.6, 7.1, 9.55, KZ0, -12.95)`. MEASURED: 0.2 mm of air to body, cover and sockets on the whole way in. The finger itself can not be thicker, the body is in the way (already 0.35 mm more touches). It gains little (5 to 6 N), so the sentence "look at the finger" stays the real protection.
2. **Two keys** in `round11_key_PLA`, one is the spare.
3. **`small_plate.py`, `PLUG`:** give the test plug its two holes (1.2 x 1.2 at z -14.75 and -12.25), or the check with the cover off proves nothing.
4. Dimple or letter on the small plate's tail cover, "TEST", so that it never looks like the real one.

---

# Second part: drill sleeve, rope post, arms, leg, nose and covers

> **Repaired the same evening:** the drill's socket is stronger now, 11 to 14 MPa instead of 27 to 37 with one drill alone at 40 N ([SOCKET](../../../kedge/round11/socket/SOCKET.md), calculated). What stands below about the sleeve is about the drill before that.

24 December 2026. Same marks: MEASURED (`evidence/out/swap.txt`, `turned.txt`: every part laid in the wrong place and turned every way), CALCULATED (`evidence/out/loads.txt`, from the team's own stresses), GUESSED. Nothing printed. Papers repaired, no shape changed. Look-alikes of all papers: [`LOOK_ALIKES.md`](LOOK_ALIKES.md).

## Faults, worst first

| | Fault | What is seen | Repair |
|---|---|---|---|
| **MUST 1** | **A left drill fits perfectly on the right arm** (nothing in the way). The picture sheet said "a left one does not fit on the right". Then both drills turn out of the ground, and the run sheet said: one is wrong, swap its wires. With swapped wires drilling turns each nut away from its lock, the drill comes loose from its motor | only at the motor test, by who looks at the thread | **done:** picture sheets of both darts: the drill fits, count the dimples. Run sheet: dimples first, wires last |
| **MUST 2** | **Every old plastic part fits into the black dart** (14 of 14 kinds). A grey arm, cap or six-sided piece holds about half | colour only; nothing if the normal plastic is black too | **done:** box at the start of the run sheet: old dart and spares away, or OLD by white pen |
| **SHOULD 3** | **The plastic dart can make the black one look better than it is.** See the table below | no | **done:** one line on the second evening's sheet and on the motor sheet |
| **SHOULD 4** | **The rope stops the dart in flight** (knot, loop on the drum). CALCULATED, rope stiffness GUESSED: 150 to 450 N. The post reaches its limit at 124 N | maybe a crack inside the tail that nobody sees; next time the dart flies on without a rope | **done:** after a jerk look at the post, pull test again before the next shot |
| **SHOULD 5** | **The drill's sleeve is the first thing to break, at the end of the arm's neck, 17 mm from its open end.** Rope pull at its limit: 40 to 57 N if both drills hold, **20 to 29 N if one holds alone**; good layers break at 60 to 88 and 30 to 44 N. *Two sums, the lower one counts:* mine said 64 and 32 N and the ring over the paperclip; the dart team's (`kedge/round11/checks/SLEEVE_OWN.md`) has the same stress for the same side force, but a leaning drill gets up to 1.31 times its share of the rope. Decided: no thicker sleeve, it is the fuse (5 g), rope 40 N at most, people to the side | white line all round, 17 mm from the open end | **done:** written at the bucket test, write down the last good weight. In soft soil the ground lets go before that (38 N in settled soil, CALCULATED); in hard soil with one drill it does not |
| NICE 6 | Upper tray goes in four ways, lower one upside down, belly cover back to front | ears or tongues at the wrong end | **done** in the sheets; arrows for the next drawing |

## Part by part

| Part | Built wrong, how | What breaks first (CALCULATED) | Is it said before the hand does it? |
|---|---|---|---|
| Drill sleeve and paperclip | clip only 10 mm in; support in the groove; jumbo clip (does not fit) | sleeve at the end of the arm's neck, 20 to 57 N of rope. Clip 10 of 40 mm in: straight pull still holds, but it can walk out | yes: "until it stops, 40 mm", "pull it hard, it moves 0.5 mm" |
| Rope post and tunnel | rope can not miss the post, there is only one way through; knot slips (GUESSED, thin slippery rope) | post 124 N black, 93 N plastic | yes: extra knot at the end, pull test 80 N. Jerk was missing |
| Arms and stop | round shaft with its flat down: lid does not go down. Wrong arm: 139 mm3 in the way. A 1 mm stone on the stop: 4 degrees less | stop horn 208 N black, 104 N plastic: never first | yes |
| Leg and its ring | six-sided piece turned round or not far enough: cap stays off the body. One forgotten: the other carries double and turns on its shaft | six-sided piece on the motor's shaft: 0.38 N m a side with rubbing, 0.18 without, 0.31 is asked. Wanted: it is the fuse, two spares | yes, both; leg check with 250 g on the bench |
| Soft nose | does not go on in any other turn | comes off by a firm pull, by design | yes. Forgotten dummy: earth in the hole, said |
| Covers | top and belly can not be exchanged; belly back to front nearly goes in | thin edges, by hand | now yes |

## Can the plastic dart lead to a wrong judgement about the black one?

| Try with the plastic dart | Wrong how | Why |
|---|---|---|
| Rope, 4 kg | **too good** | uses 43 % of the plastic post's limit; 8 kg on the black one use 65 %. The same proof would need 6 kg on plastic |
| Paperclip ring, 2 kg along the drill | **too good** | presses the ring with 0.6 MPa. In the ground the pull comes from the side: 15 MPa at 4 kg |
| Anything that holds in PLA | **too good** | plastic layers weld well; black nylon from a damp roll does not. Only the first black piece shows that |
| One motor: the six-sided piece rounds off | **too bad** | black holds about twice as much there |
| A crack from a fall or in hot sun | **too bad** | PLA is brittle and soft from 55 degrees, black nylon is neither |
| Fit of covers, tray, leg's hole | both ways | black shrinks another way: small black piece first (`WHEN_THE_FIVE_SIZES_COME`) |
| Arms' angle, corner, swing, order of building, drill bites or not | right | only shape counts, but the old drill has a wider thread than the new one |

## Attacks that failed

Hinge caps, arms, holder, leg and nose on the wrong side or turned: 31 to 1,108 mm3 in the way, they stop. Tail cover turned: 12 mm3. Lid turned: 4.6 mm3, its tongues are at the wrong end. Tail cover's screws, holder's screw: factor 21. The arms' stop is never the weakest place.

## For the owner of the shapes

Marks as listed at the end of `LOOK_ALIKES.md`. A thicker ring over the paperclip is not asked for: from 0.75 to 0.90 mm it gains only 3 % (`kedge/round11/checks/ring_wall.txt`).

---

# Third part: the program fails and the winch pulls on

24 December 2026. **"The winch stalls at about 75 N" was wrong** and is corrected everywhere it stood. 75 N is what the winch parts are drawn for. The rope test of 80 N stays: the post is not made for more. All numbers CALCULATED (`evidence/out/pull_chain.txt`), the motor GUESSED (6 N m, 4.5 to 12), nothing measured.

**How hard can it pull?** With the program: 40 N, never over 50. Without it: about 175 N with a full drum (131 to 350), 236 N with a nearly empty one (177 to 472). But there is a fuse already: **two bits of plain filament in the small gear cut at 104 to 149 N (full drum), 141 to 202 N (nearly empty).** So about 200 N is the most, as long as filament is in there and not a screw or a nail.

| What gives, lowest first | At, N in the rope | What happens |
|---|---|---|
| Soil lets go | 3 to 14 dry sand, 10 to 28 dug bed, 20 to 60 settled | the whole dart comes back along the rope: 1.7 m/s from 40 N, 2.6 from 60 N |
| Rover tips onto its nose (30 cm between axles, level) | 22 / 27 / 40 / 53 for 3 / 5 / 10 / 15 kg | falls forward in 5 to 8 seconds, rope goes slack |
| Drill's sleeve, 17 mm from its open end (two sums, the lower one counts) | limit 20 to 29 if one drill holds alone, 40 to 57 with both; good layers break at 30 to 44 and 60 to 88 | drill stays in the ground, **the dart flies back without it**, 3 to 4 m/s |
| **Two bits of filament** | **104 to 202** | drum turns free, rope goes slack, nothing flies |
| Rope post in the dart | 124 to 250 | the dart stays, the bare rope end whips back |
| Arms' stop 208, knot in the rope 270 to 330 (GUESSED), winch's gears about 390, frame screws 560, motor plate over 700 | | never, the filament goes first |

**Is the first thing that breaks harmless?**
- In nearly every real case nothing breaks: the soil lets go or the rover tips first. The dart then flies back at 40 to 60 N, program or not. The rule for that is there: 3 m to the side, glasses.
- Only with a root or stone, a rover that can not tip and a dead program does a part break, and it is the **sleeve, not the post**. The dart comes back a little faster (3 to 4 m/s, 1 to 2 J), at the same people, who stand at the side anyway.
- A post already cracked by a jerk can go earlier. So: pull test again after every jerk (in the run sheet).

**A cheap change? No.**
- *A printed link that breaks at 70 N:* not worth it. The soil lets go below 60 N and the sleeve breaks before 70 N anyway, a link breaking at 70 N throws the rope end just as the sleeve does, and it is one more part to forget.
- *One bit of filament in place of two* costs nothing and would cut at 52 to 100 N, before the post and where the sleeve goes too. **I advise against it:** it holds the draw of one spring (2.2 times), of two hardly (1.1), of three not (0.7). Forgotten before a day with more springs it cuts in the middle of a draw, and then a half loaded launcher stands there. That is worse than what it cures.
- **What must stay: filament, plain PLA, two bits. Never a screw or a nail.** It is already in the building sheets.

**Added to the papers that speak of pulling** (run sheet, pull test, motor card, safety chapter, mounting sheet): the first real pull is on a strong post with the luggage scale, never on the dart, nobody in line with the rope.
