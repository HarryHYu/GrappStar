# When does the drill's sleeve break? A second sum of our own

24 December 2026. **CALCULATED, nothing tested.** Made before reading the text of the other sum (its result, 64 and 32 N, was already known from a message). `sleeve_own.py`, `sleeve_own.json`.

> **This is the first, thinner drill** (it is also the plastic one that is already printed). The black drill got a stronger shape the same evening: 8 to 10 MPa with both drills, 11 to 14 with one alone ([SOCKET](../socket/SOCKET.md)).

**Answer: at about 40 to 57 N of rope pull the sleeve reaches its limit of 20 MPa between the layers, if both drills hold. At 20 to 29 N if one holds alone. In the soil depth really reached, the ground lets go long before that.**

## The model
The sleeve sits on the arm's round neck with 0.2 mm of play. The soil pushes the drill sideways far out (74 to 92 mm from the hinge), so the sleeve levers itself against the neck: 20 N at the drill become 62 N at the mouth and 82 N at the neck's end. Here the sleeve touches the neck only where it really touches. Checked: a tube in bending (3.595 and 3.595 MPa), a squeezed ring (0.590 and 0.577 mm), a finer mesh (28 and 28 MPa), a soft and a hard neck (28 and 27 MPa).

**Side force on the drill:** it leans at 50 degrees, so the soil pushes on it with 1.0 (soil rubs) to 1.31 (no rubbing) times its share of the rope pull.

| Side force on one drill | Between the layers, end of the neck | Between the layers, at the groove | Round the ring, mouth |
|---|---|---|---|
| 10 N | 8 MPa | 3 | 16 |
| 20 N | 13 | 7 | 27 |
| 30 N | 21 | 8 | 37 |
| 40 N | 28 | 10 | 47 |
| 50 N | 34 | 13 | 58 |

**The worst place is not the thin 0.6 mm ring over the paperclip, but 15 mm further in, where the end of the arm's neck presses from inside.** The sleeve is 1.2 mm thick there.

## At which rope pull (soil pressing 78 to 85 mm from the hinge)

| Between the layers | Means | Both drills hold | One alone |
|---|---|---|---|
| 12 MPa | badly dried black roll breaks | 24 to 35 N | 12 to 18 N |
| 20 MPa | the limit we allow | 39 to 57 N | 20 to 29 N |
| 30 MPa | good black layers break | 60 to 88 N | 30 to 44 N |
| 15 MPa (PLA, our careful number) | dry tries in PLA | 31 to 44 N | 15 to 22 N |

30 MPa: one maker states 30.2 for its PPA-CF, measured its own way, after three days in normal air ([data sheet](https://cdn.shopify.com/s/files/1/2104/4351/files/Raise3D-Industrial-PPA-CF_TDS.pdf)). Not our roll. 12 MPa is a guess. For PLA I found no good measured number. PLA can also crack along the mouth's ring: that sees about 45 MPa at 38 N on one drill.

**Drill only 3 cm deep:** the lever is longer (soil presses at about 92 mm), the sleeve reaches 20 MPa at 18 % less force. But the soil holds far less there.

## Which comes first?

| Ground | It lets go at | Sleeve then | First |
|---|---|---|---|
| Depth really reached, settled soil | 2 to 10 N | 5 to 6 MPa | **the soil**, by a wide margin |
| All the way in, both drills | 38 N | 13 to 19 MPa | the soil. With a badly dried roll: the sleeve |
| All the way in, one drill carries all | 38 N | 26 to 37 MPa | **the sleeve**, or both together |
| Very good soil, both | 60 N | 21 to 30 MPa | the soil, just |

At the program's rope limit of 40 N: 13 to 20 MPa with both, 28 to 38 MPa with one alone.

## Compared with the other sum
It says 64 and 32 N for 20 MPa, 96 and 48 N for breaking. **The two models agree:** with the same side force (28.7 N) its program (`docs/review/attack_dart/evidence/hub_ring.py`) gives 19.6 MPa, mine 20.0, and both find the worst place at the end of the neck (x 25.4 and 26). The two programs share no code, but the same drawing and the same idea of the contact.
1. **From rope to drill.** It takes half the rope pull as side force. The drill leans, so it is 1.0 to 1.31 times that. This makes my numbers lower, and it is the largest difference.
2. **Where the soil presses:** 78 mm there, 78 to 85 mm here. A little lower again.
3. **Words:** the texts call it "the ring over the paperclip". That ring sees only a third of the stress between the layers. White lines are to be looked for 15 mm further in as well, about 17 mm from the open end.

**Left out:** the motor's steel shaft probably carries a part, then the sleeve sees less and the motor more. Jerks, cracks and scratches from cleaning make it worse. The arm's stop and a turning drill are not in it.

## Does round 12 need a thicker sleeve?
**No. "The drill's sleeve is the fuse, it costs 5 g" is an honest answer, as long as the rope stays at 40 N or less and people stand to the side, because the dart comes back when it breaks.** A shallower groove changes nothing (29 instead of 29 N at the drill). Only a sleeve 0.4 mm thicker all along would help (37 instead of 29 N), and there is no room beside the body.
Worth more: dry the roll, and round the end of the arm's neck in round 12. The rounding is an idea, not calculated.
**The bucket test of the run sheet** (3.8 kg at 78 mm) puts about 26 MPa on the sleeve. That is over the limit: expect white lines, and use a drill you can spare.
