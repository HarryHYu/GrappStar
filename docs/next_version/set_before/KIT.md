# The kit: how it goes together, and the sums

23 December 2026. **All calculated. Nothing printed, nothing tried.** Test: [TEST_SHEET.md](TEST_SHEET.md).

![The parts](img/parts.png)

## Put together

Screws M3 x 8 cut their own thread into the plastic. Turn slowly and stop when the head touches. Only the coupler gets two brass inserts, melted in level with the outside.

1. **Rails into the foot,** one screw from outside on each side (2).
2. **Motor into the box** under the tray, shaft down, wires out through the slot. Then its floor over the shaft, 2 screws (2). The motor hangs loosely by 0.2 mm. That is meant.
3. **Coupler on to the shaft** from below until it touches the floor, then back 0.3 mm. One screw through each brass insert against the shaft (2). They press on its thread: firm, not with force.
4. **Carriage over the rails** from above. It must fall by itself. If not, file the inside of the guides.
5. **Screw into the coupler,** flat side to flat side, one screw (1). The handle has one more (1). One spare. Together 9.

The weight never rests on the motor: the floor of its box presses on the coupler. A drop of oil or candle wax there helps.

![Pulling and turning by hand](img/pull.png)

## The parts

| Part | g | | Part | g |
|---|---|---|---|---|
| Screw, 11.5 x 100 mm, core 8.4 | 8 | | Two rails | 36 |
| Eye | 6 | | Foot | 23 |
| Handle, hook hole 51 mm from the middle | 11 | | Carriage and motor floor | 30 |
| | | | Coupler | 13 |

Both files were opened and sliced by the real Bambu Studio 2.9.2 without a warning: 0.9 and 3.0 hours, 25 and 101 g with brim, layers 0.28 mm. No two parts overlap, tried along the whole way of 110 mm in 12 steps (`kit.py`).

The screw prints lying on a narrow flat side, so the layers run along it. The flat side costs a piece of the thread. The core is thin at the point and full thick after 48 mm: thin to get in, thick where it bends most.

## The sums (`sums.py`, results in `sums.txt`)

- **Push:** full bottle and carriage 15.8 N. A 5 kg rover can give 23 N before its rear wheels lift, two thirds of that is 15.
- **Turning:** settled soil needs 0.074 N m, plus 0.010 for rubbing at the motor floor. The motor should stop at 0.087 and stalls at 0.13. **So there is almost no reserve.** Lawn needs 0.16: too much.
- **Getting in,** 60 soils with the measured hardness of `soil_hardness/HARDNESS.md`: all the way into settled soil in 3 % if the core must push all soil aside, in 23 % if the thread carries it up. Dug bed 73 and 83 %. By hand, with more turning force, settled soil 35 and 100 %.
- **Bending:** at 60 N 28 to 44 MPa, at the 5 kg stop 22 to 36. PLA breaks at about 50 along the layers, black nylon at about 80. So PLA stops at 5 kg.
- **Hold,** 10 cm deep, two formulas: settled soil 61 / 13 N, dug bed 22 / 6, damp sand 22 / 5, dry sand 4. The high one fits measured posts better.
- **Tipping:** with the bottle on top it falls over at 10 degrees or at a push of 2.2 N near the top of the bottle. Hence the hand round it. The motor can turn the slide with 2 N at each end of the foot: hence the stone.

## Not sure

- The hardness of this garden decides almost everything.
- The two small screws on the shaft: 0.26 N m of grip against 0.13 is a guess with friction 0.15. They may mark the thread of the motor shaft a little.
- If the screw stops half way, the cord round it at the ground is a makeshift. It can slip up the thread.
- A printed point gets blunt. File it again after every three screws.
- How much current is 0.087 N m on this motor was never measured. The kit has no current limit, so the finger on the switch is the limit.
- A real rover would also have to turn the screw out again with the motor. This kit does that by hand.
