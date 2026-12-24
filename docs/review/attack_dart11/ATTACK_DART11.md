# Attack on dart round 11: soft collar, hard seat, soft bridge, key of the ON plug

24 December 2026. MEASURED = on the final shapes (`kedge/out39`; key and collar compared with the print files: the same), CALCULATED, GUESSED as marked. **Nothing is printed or tested.** Programs and results: `evidence/`. Only papers were changed, no shape.

**Not attacked yet** (places 6 to 10 of `docs/review/attack_launcher/PLAN_DART11.md`): drill sleeve, rope post, arms, leg, nose and covers.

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
