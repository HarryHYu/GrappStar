# Second look at the light launcher, only the repaired places

24 December 2026. State `helper/light-launcher` 79a9d97e, the short one. MEASURED = in the STL files with my own programs (`evidence/second_look*.py`, results in `evidence/out/`). The rest is CALCULATED or GUESSED as marked. **Nothing is printed or thrown.**

**In short.** The big faults are gone: the hooks fall in, the order is right, the line has room. **Four small things are left to change before printing or before the first spring:** the safety cord must come out completely, the rubber band cannot go where it is drawn, the hook pin is printed in the air, and one post is weaker than the sum says.

## To change

**1. MUST. The safety cord can stop the shot, in the hand of the person who pulls.**
Nothing on the hooks or the pusher catches it: the straight cord passes the hooks with 3.5 mm or more to spare over the whole way, and only slides over the smooth pin and its block (MEASURED). The danger is the other end. One end stays tied to the rail, the cord runs through the pusher, and the sled pulls **33 cm** of the loose end forward. Whoever has just pulled the bow still holds that end. With 10 cm of slack the sled is stopped after 5 cm, and the cord runs through the fingers at about 6 m/s (CALCULATED). A half knot left over from the bow can do the same.
*Repair, no new part:* tie nothing to the rail. Lead the cord as a **ring** through the rear hole and the pusher's hole, and tie its two ends **to each other**, short end 5 cm, long end 3 m. **Pull the long end until the whole cord lies at your feet. Only then the hooks.** This also shows that it is really out.
*Test without spring:* hang 5 kg on the ring for a minute, then open it from 3 m, ten times out of ten. The line is slippery, some bows slide open or lock.

**2. MUST. The rubber band has no way round the rail at x -2.** The rear foot stands exactly there, solid from the rail down to the deck (y -12 to 12, MEASURED). And with the launcher standing, a closed band cannot be put on at all, because the rail is fixed at both ends.
*Repair, only words:* the band goes through the two notches and then under the rail **in front of the foot**. I laid a 1.4 mm band there: it touches nothing, also with the sled 0.9 mm further back. Loop about 15 cm round. Put it over the rear rail half before the sled. If it breaks later: lead a cut band under the rail and knot it.

**3. MUST for the print. The new hook pin starts in the air.** In `print/hook_pin.stl` only the edge of its flat head lies on the bed. The 52 mm long round part begins **0.8 mm above it** (MEASURED), and supports are planned only for drum and pusher.
*Repair:* lower edge of the head level with the pin, and a small flat along the pin's underside. **At the same time make it 5.6 mm thick, not 6.** With every face printed 0.10 mm too fat, the 6 mm pin does not go through its holes; 5.6 does. The hooks must fall freely, or the band cannot close them.

**4. SHOULD. The rear foot's post: factor 0.9 at 1,000 N, not 2.7.** `sums.py` takes 14 mm of lever. But the thin post (12 mm wide) goes down to the foot plate, and there the lever is 33 mm: **29 MPa across the layers, 25 allowed** (CALCULATED, if this foot carries the whole blow alone; the screws and the front leg help a little). For the short one with 5 mm of give (475 N) it is 1.8, fine. For the long one it is not.
*Repair:* the post 22.4 mm wide all the way down, as it already is at the top. It meets neither rail, sled nor spring (MEASURED). Then 15 MPa, factor 1.6.

**5. SHOULD. The keys in the joint: file them, do not hammer.** They have 0.15 mm of room on each side. With 0.10 mm of print error on every face they do not go in. *Repair:* 0.3 mm of room above and below, where no load is. The two loaded sides stay as they are; file them until the plate goes in by hand.

**6. SHOULD. "Not throwing after all?" has one bad moment.** As written, bow and hooks are open first and the bar comes out after that. Then one hand holds the spring, one person holds two hooks up, and a third arm goes to the front.
*Better order, same parts:* bar in. T handle's cord on, somebody holds it. **Bar out while hooks and safety cord still hold.** Safety cord out. The other person lifts both hooks and keeps them up until the sled has moved 2 cm. Let it forward slowly.

## Tried again, and good

| Place | What I found |
|---|---|
| B1, ramp under the nose | hooks are lifted 7.0 degrees at most and fall in. Still so with every face 0.2 mm too fat (8.0 of 14). They stop the sled within 0.7 mm |
| Room to pull back | the sled can go 1.0 mm behind its place. The hooks are down at +0.6, with 0.2 mm of error at 0.0. Enough, but feel for the click at both |
| New order of A2 | right. Scoop first, bar while the hand holds. No empty shot is possible |
| Red bar, 26 mm high | stops the 104 g scoop after 1.8 mm and the 69 g one after 16 mm. It would pass over only if the scoop's front were thrown up 10 degrees or more; the pusher presses higher than the bar, so it is held down |
| Line over the bar | 34 mm of room (104 g), 22 mm (69 g) with the bar lifted, by my own measure |
| Tray | both screw heads sit free in their cones, 0 mm3 in the way |
| Print files | 20 files, all closed, one body each, same volume as drawn. Of the changed small parts only the pin starts in the air |

## Not checked
The band's force and age, the bow in your slippery line, the winch box again, the long one's own parts, and everything a real print does.
