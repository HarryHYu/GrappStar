# Flags for the wires

Three sheets to print at 100 %, scissors and clear tape, nothing to buy: `FLAGS_evenings.pdf` (C and D, 1 page), `FLAGS_launcher.pdf` (1 page), `FLAGS_dart.pdf` (new body, 2 pages). Each flag says its number, the colour in words, where this end goes and where the far end goes. Thick frame: a wrong place can kill a board or short a battery. A wire up to 80 mm gets one flag in its middle.

Made by `flags.py` from the project's own wire lists; a changed list changes the flags. `test_flags.py` holds every flag against the lists, the programs' pins and the two wire guides.

**Do they help? A trial on paper, 24 December 2026.** Two fresh readers (computer readers, not people), the launcher's 21 wires in a heap, one end of each already fixed and hidden, the other end loose. Each did one heap with flags and one without, in opposite order. Without flags they had the wiring table.

| | Without flags | With flags |
|---|---|---|
| Reader 1 | 4 of 21 wrong | 0 |
| Reader 2 | 4 of 21 wrong | 0 |

All eight wrong ends were pairs that look the same: the thick reds B+ and M+, the thick blacks B- and M-, the white wires of the right and left lever. **B+ and M+ exchanged puts the battery on the driver's output: that can kill it.** Who follows the wire guide one wire at a time meets no heap; the flags help on the next day, and when something has to come off again. Small trial: it shows that these pairs can not be told apart, not how often a person goes wrong.

Evenings: wire D-1 is the free end of C-E and D-2 of C-F. The list of evening D says "converter OUT+", the wire itself ends at the hole board of evening C. Electrically the same place.

## Is there enough wire?

`ENOUGH_WIRE.pdf`, one side, for the back of `FLAGS_evenings.pdf`. Made by `enough.py` from the same lists: metres per job, thickness and colour with 15 % waste. `test_flags.py` adds the lists up a second time. Evening D takes the free ends of evening C as its wires 1 and 2, they are counted once. The launcher's 14 AWG has no length in the list, the parts list says about 1 m each.

**Warmth is calculated,** for no warmth lost: the most it can be. Joining a battery with a wire to feel it was left out on purpose, that is a short.

**Usual thickness of old cables:** USB 28 for data and 24 for power in one [shop's cable](https://www.monoprice.com/product?p_id=5443); servo leads 26, heavy ones 22 ([forum](https://community.robotshop.com/forum/t/servo-wire-gauge/13854)); network cable 24, soft ones also 26 ([maker's page](https://www.monoprice.com/p/resources/cat5-cable-gauge-and-grounding-explained-for-smart-installs)); 0.75 and 1.5 mm² loudspeaker cable are about 18 and 16 AWG ([shop's guide](https://www.audiovolt.co.uk/blogs/av-insight-background-audio-advice/speaker-cable-guide-choosing-the-right-cable-for-your-setup)). These come from search results, the pages themselves were not read. That is why the page has a test with 10 turns.

**One fresh reader (a computer reader)** got a described box of ten leftovers with four traps in it (1.5 mm² loudspeaker cable, aluminium, a stiff network cable, a mains cable) and ten jobs. No trap was taken, thickness right 10 of 10. One colour was wrong, wire 1 as red: the page did not say that the colour stands on the flag. It does now, with eleven other repairs. A second and a third fresh reader (computer readers) read the repaired page. The second one took no trap again in ten jobs and found a real mistake: 5 cm of bare wire is too short for ten turns, 15 cm round a nail of 2 mm is right. The last small repairs were not read again.
