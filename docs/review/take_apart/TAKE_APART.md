# How does it all come apart again?

24 December 2026. Every joint of the launcher by hand, its winch, the motor side and the dart. **MEASURED** = in the drawing's solids, **CALCULATED** = own sum, **GUESSED** = judgement. Nothing was printed or taken apart. How HARD a part sits no drawing can say.

**Answer.** Everything comes apart, nothing is glued, and **no shape has to change now.** Every way out is free, also with everything round it that is still there. New here is the question whether a hand or a tool gets hold of the part. For some parts no finger does, and the pages did not say what to do instead. They do now.

How it was tried: the book backwards (`launcher.py` with `base/tools/build_check.py`; for the dart the ways of `kedge/check37.py`), and at every part some hundred places for a finger tip, a pencil, a small screwdriver, pliers (`grips.py`). All lines: `out_launcher.txt`, `out_dart.txt`.

## What was wrong, worst first

| | Where | What happens | Repair |
|---|---|---|---|
| **1 MUST** | dart, the leg | **It lies flush in the body, no finger gets under it** (MEASURED, both darts). A thin blade does, but only at the two ears near the nose and at the edge of the clear cover. The sheet said "lift it straight up". He would lever at the clear cover or bend the arms | turn the dart over, it falls into the hand (it is loose there: 0.1 to 0.2 mm, MEASURED) |
| **2 MUST** | dart, holder of the leg motor | "One screw, pull it down." Only one place gives a hold: the open slot at the nose end of its foot (MEASURED) | "hook a small screwdriver into the open slot and lever" |
| **3 SHOULD** | BOOK_1 p. 17 | "Crank off when you put it away": **the crank's screw goes out and in every time, straight in plastic.** The most used thread of all | only the screw at the extension; both come off together. That thread is in the sleeve, black later, and it has a second hole on the other side: turn the extension half a turn when the first is worn |
| **4 SHOULD** | BOOK_1 p. 4 | The round plate's screw was to go in and out three times only as a test. Together with the building that is 6 times in one small hole | once |
| **5 SHOULD** | BOOK_1 p. 7, motor side "The line" | The round bearing plate lies flush in the frame, nothing gets hold of it | the shaft pushes it out: it touches the plate after 1.5 mm (MEASURED) |
| **6 SHOULD** | BOOK_3, black parts | How do the old keys come out of their pockets? | small pliers on the key's nose, pull to the middle: loose after half a millimetre, jaws up to 3 mm thick fit (MEASURED) |
| **7 SHOULD** | both | The likeliest way to break something: one forgotten screw, then force | "Something sticks? First look for a screw you forgot. No hammer" |
| 8 NICE | dart, lower tray | "The lower one follows." It does not say how, and the two thin tongues at the tail invite the pliers | screwdriver on the front edge, never at the tongues |

## The table: launcher and winch

Thread: **brass** holds many times. **Plastic**: about 10 (GUESSED; for screws made for plastic one shop says 10 to 20 in PLA, I found no real test). "Planned" = how often the books put that screw in until the first spring.

| Joint | Way out | Tool | Thread, planned | Verdict |
|---|---|---|---|---|
| Crank on the winch | tongue aside, pull | finger, hex key | plastic, 1 | good. The tongue bends 1.0 % (CALCULATED), PLA takes about 2 once: often is fine |
| Extension and crank | off to the left, together | hex key | plastic, 1 + **every outing** | good now, see 3 |
| Round bearing plate | the shaft pushes it | hex key, hand | plastic, **4** (was 6) | good now |
| Winch shaft, collar | push at the six sided end, turn | hand | none | good |
| Drum, soft fingers | up and out of the open frame | hand, hex key | plastic, 1 | good; the collar's screw only on the key |
| Winch off the rail | 2 screws, back | hex key | brass, 2 | good |
| Square blocks | stand out 4.5 mm | **small pliers** | none | good, vaseline helps |
| Sled and yoke | to the rear, winch off first | hand; hex key | brass, 2 | good |
| Soft bumpers | to the rear, then sideways | hand, hex key | plastic, 2 | good, sled a hand back |
| Left side plate | crank off, to the left | hand, hex key | brass, 3 | good; hold both gears |
| Rings | off by hand | hand | none | good |
| Launch sleeve, gear axle | push at the thin end, out to the right | thumb; hex key | axle: plastic, **3 to 4** | good; the two axle screws are the next to watch, that plate stays plain |
| Two gears | to the left, down | hand | none | good |
| Bearing, drive gear | from behind | thumbs | none | good |
| Bearing, big gear | two holes from behind | **pencil** | none | good since the holes |
| The two loose keys | to the middle | **small pliers** | none | good now |
| Rails off the right plate | to the left | hand, hex key | plastic on that side, 2 to 3 | good |
| Deck tiles, feet | nose up, forward; tiles straight up | hand, hex key | brass, 2 | good |
| Spring pins | outward | **pliers** on the flat plate, hex key | plastic, 1 + **every outing** | works, no finger holds it. Screw does not bite any more: a new pin (4 small prints) |
| Red bar | forward 3 mm, then pull | hand | none | good |

## The motor side

Read together with [BY_MOTOR](../attack_launcher/by_hand/BY_MOTOR.md).

| Joint | Way out | Tool | Verdict |
|---|---|---|---|
| Lid, box | to the left; box 6 mm back first | hand, hex key | good, plastic thread |
| Boards | up; the computer board tips over its plugs | fingers at the edge | good. The fuse hangs in a cable tie: cut it |
| Third lever, then the motor unit | lever first, then 2 screws, to the right | hex key, both hands | good, two people |
| Left and right lever | up along the wall; straight to the side | hex key | good. **The thinnest parts of the launcher, the first a tired hand breaks** (GUESSED) |
| Long bar, three gears, winch gear | to the right | hand, hex key | good |
| Main shaft, main gear, small gear | pull | hand | good; pull the two bits of filament first |
| Bits of filament | push the plain end, pull the head | pliers | good, by design a wearing part |
| Cover, shaft, ring, disc | see BY_MOTOR | fingers | good, inserts in brass |

## The dart

| Joint | Way out | Tool | Thread | Verdict |
|---|---|---|---|---|
| ON plug, rope | pull; untie | hand | none | good |
| Soft nose | forward, a firm pull | whole hand | none | good, no tool: a blade cuts it |
| Hinge caps | sideways | fingers, hex key | brass | good |
| Six-sided pieces | their own screw is the handle | hex key, pliers | plastic, few turns | good; two spares |
| Leg | **turn the dart over** | hand | none | good now |
| Arms with drills | sideways | hand | none | good; wires first in the third build |
| Drill off its arm | paperclip out | knife tip, pliers | none | good; new clip each time |
| Drill's nut | against its brass ring | pliers | steel | good |
| Tail cover, both covers | back | hex key, hand | brass | good |
| Lid | 4 mm back, up | finger, screwdriver at the rear edge | none | good; its two thin tongues are the first thing to snap |
| Round shafts | sideways | pliers with tape | none | good |
| Holder of the leg motor | **lever at the open slot of its foot**, down | small screwdriver | brass | works, one place only |
| Upper, lower tray | back | small screwdriver on the front edge | none | good; not at the tongues |
| Soft clamps, collar, bridge | up | fingers; near the cells never metal | none | good |
| Brass inserts | screw half in, hot iron, pull | iron, pliers | | works; the hole is then a little bigger (GUESSED) |

## What a tired student breaks first (GUESSED)

1. Anything at all, by pulling while one screw is still in. 2. A contact lever, by leaning on it. 3. The tongues of lid or tray in the dart. 4. The thread of a screw in plastic, by one more turn. 5. The drive gear, by dropping it.

## For the next dart, not for the parts that are printed or being printed

1. **Holder of the leg motor:** a notch 6 wide, 1.5 deep at the rear edge of its flat bottom, opposite the slot. Then a small screwdriver levers at both ends and it does not tilt in its well.
2. **Leg:** a hollow for a finger nail, 10 wide and 1.5 deep, in the top cover under the wide end, at the tail. Then it lifts without turning the dart over. Check first that the drill's thread does not catch there.

## Not checked

How hard anything sits after weeks in the sun, with sand, or printed too fat. How often a thread in this plastic really holds. Wires, plugs and solder joints: only the parts.
