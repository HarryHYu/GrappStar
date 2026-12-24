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
