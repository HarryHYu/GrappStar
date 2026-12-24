# Sizes from a photo

The student measures nothing. They send photos, the assistant reads the sizes off, **with an honest error**. Nothing here has seen a real photo yet: everything was tried on photos that the computer drew itself.

| File | What |
|---|---|
| [HOW_TO_TAKE_THE_PHOTO.pdf](HOW_TO_TAKE_THE_PHOTO.pdf) | one page for the student, six pictures |
| [FOR_THE_ASSISTANT.pdf](FOR_THE_ASSISTANT.pdf) | one page: how to do it, what to trust, what to try with a gauge |
| [RESULTS.md](RESULTS.md) | all numbers of the bench |
| `photo.py` | the program: `clean`, `zoom`, `things`, `motor` |
| `fake.py`, `bench.py` | draw photos with known sizes, measure them, write `results.json` (about 17 minutes) |
| `make_pages.py` | both pages and RESULTS.md from `results.json` |
| [the day the motor photos arrive](../motor_day/MOTOR_DAY.md) | one page: from the photos to the print files and the answer |
| `test_photo_sizes.py` | hostile files, one scene of each kind, page against bench |

Needs `pip install opencv-python-headless pillow numpy`, for the pages also playwright.

**The motor** is measured by `base/tools/measure_photo.py`, which was there before: three photos, the height comes out by itself. Two things are new. It now finds the card also from 40 cm and from the side (before, the far big hole was often not among the 16 largest, and it gave up). And `photo.py motor solve` prints errors that are true: the old "sure to 0.01 mm" only says that the points agree with each other, the sizes were 0.1 to 0.3 mm off, and the toothed wheel 0.8 mm too small.

**Short answer.** Three photos of the motor in the card: 0.3 mm. A flat thing on paper beside a ruler, its height known: 0.4 to 0.5 mm. Brass inserts: 0.6 mm, so 4 and 5 mm can only just be told apart. Height forgotten, or only one photo of the motor: 1 to 3 mm wrong. Fits, threads and slots: never from a photo, print a gauge.

**No real photo goes into this repository.** Everybody can read it. Work in a folder outside, or in a new folder named work beside this page (git leaves it out), and delete the photos when the sizes are written down.
