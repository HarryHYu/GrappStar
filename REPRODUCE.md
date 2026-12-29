# Can you get the same numbers?

Try it. One command runs the calculations behind the numbers in `docs/report` (report, short report, papers) and the tests of the programs, and says for each: **same**, **differs**, or **can not run here because**. Nothing of this project has been fired or tested in soil. So this shows only that the sums are what we say they are. It does not show that they are true.

## What you need

- Linux or a Mac. It was tried on Linux only.
- Python 3.12 or 3.13 (not 3.11: `numpy` 2.5.5 on the package list needs 3.12), `git`, `make`, a C and a C++ compiler (`gcc` and `g++`, on a Mac: `xcode-select --install`).
- Node 20 or newer with `npm`, for the landings and some tests. `pdftotext` (package `poppler-utils`, on a Mac `brew install poppler`), for tests that read our PDFs. Without them those lines say "can not run here", the rest runs.
- About 15 GB of free disk, about 8 GB of memory, the internet for the first start.

You do not need: a slicer, a CAD program, Blender, a rover, a key or an account.

## Do it

```bash
git clone --depth 1 --filter=blob:none --sparse -b dart-v1 https://github.com/harryhyu/grappstar
cd grappstar
git show HEAD:scripts/reproduce/folders.txt | git sparse-checkout set --no-cone --stdin     # only what is needed, about 1.4 GB, a minute or two
sh scripts/run_all_checks.sh
```

If git says that `git lfs` is missing: put `GIT_LFS_SKIP_SMUDGE=1` in front of each git command. Those big files are not needed.

It took 27 to 35 minutes in three runs on 4 cores of 2.1 GHz, and about 2 minutes more the first time, for the packages. At the end a table stands on the screen and in `.reproduce/RESULT.md`.

| Only a part, or more | |
|---|---|
| `sh scripts/run_all_checks.sh more pages` | only the rest: 85 calculations that no number of the reports hangs on or that take long, long tests of old drawing tools, and 19 tests of our pages in a browser. Those need `playwright` with its Chromium. 38 minutes |
| `sh scripts/run_all_checks.sh all` | everything together, a little over an hour (the two parts were timed one after the other, never as one) |
| `sh scripts/run_all_checks.sh sums` | the calculations and the numbers of the reports |
| `sh scripts/run_all_checks.sh tests` | the tests of the programs |
| `sh scripts/run_all_checks.sh kedge/soil` | every line of `scripts/reproduce/jobs.txt` with these words |
| `JOBS=2 sh scripts/run_all_checks.sh` | on 2 cores |

It installs its packages into `.reproduce/`, not into your computer. It works on copies, the project's own files stay as they are, and it checks that at the end. It loads packages from pypi.org and npmjs.org. **It sends nothing.** Delete `.reproduce/` and nothing is left.

## What counts as the same

- A saved result and the new one are compared number by number. The last printed digit may move by one, large numbers by one in a thousand. Another processor rounds in another way.
- Then the sentences of the reports are built again out of the **new** results and must stand in the report word for word (`scripts/reproduce/ledger.py`).
- Every number that no program makes again goes on a list with its source: `.reproduce/NOT_REMADE.md`, a copy is [scripts/reproduce/NOT_REMADE.md](scripts/reproduce/NOT_REMADE.md). Such numbers were measured by others, counted while reading, guessed, chosen, or read off a drawing. The program opens each named file and looks for the number. Where it can not find it, or finds it only by accident, `found_by_eye.txt` says where it is.
- On 24 December 80 of these numbers were drawn by lot (seed 20261224) and looked up by eye. 14 had a wrong or useless source and 1 was out of date in the report itself. So the whole list was gone through and written new.

## What came out on 24 December 2026

**In a fresh copy from GitHub:** 236 jobs. 75 calculations gave the saved numbers, 28 have nothing saved to compare with, 1 gave another number (one landing on a 12 degree slope, see below), 3 could not run (two need a slicer, one needs OpenCV). 125 tests passed and 4 failed. Two of these needed files that the short copy did not have, one asked for a sum to be run again after a drawing file had changed (same numbers), and one compared a page of ours with an older table. All four are repaired and pass one by one, in the short copy too.

**In the full project, on a second machine:** 234 jobs. 77 calculations gave the saved numbers, 28 have nothing saved to compare with, 1 gave another number (the landing in the table below), 1 could not run. 127 tests, 7 of them failed at the first go: two were too slow beside the other jobs, two missed a new page that was not yet stored in git, one needed a package that is not on the list, and two saw a print file while a calculation was writing it. The causes are repaired. All seven pass when run again; the whole check was not run a second time.

In the long report, the short report and the papers the pieces of text that hang on a sum were built again out of new results. In the first run some did not come out the same. The reports are corrected since then, and in the last run all 102 pieces agreed:

| It said | The program says now | Why |
|---|---|---|
| upright after 1409 of 1410 landings (short report: 639 of 640 on slopes) | 1410 of 1410 (640 of 640) | one landing on a 12 degree slope slides away on one computer and stands on another. Such a landing hangs on the last digits |
| rover program: 579 fast and 29 slow tests; dart program: 416 checks | 701 and 32; 430 | tests were added later, all pass |

**A saved result older than its program** is found by a test now: `docs/build/test_saved_results.py`. For 115 calculations `scripts/reproduce/saved_from.json` remembers from which files the result was made. When one of them is changed, the calculation is run again, and other numbers turn the test red. `python3 scripts/reproduce/fresh.py changed` shows them, with `--take` it saves them. Then every paper that says the old numbers has to be corrected. On 24 December the sums of the shot on the rover (`docs/rover/sums`) and `base/out/d51/physics/motor_chain.json` were behind, from the time before the springs became weaker, and were made again. Three outputs under `docs/next_version/set_before` are still behind and are not watched.

With the words `more pages`, in one go: 85 calculations and long tests and 20 tests in a browser. 57 gave the saved numbers, 14 have nothing to compare with, 5 gave other numbers (the old files named above, and 8 of the 272 numbers for a warped part), 29 tests ran and 4 of them failed. Two of these four needed a folder that the short copy did not have, one can only run after another test, and one had not followed a change of its page. All four are repaired and pass.

## What can not run here

- **Drawings and print files.** They need CAD programs and a slicer. So sizes, masses out of the drawing, print times and plastic are read, not made again.
- **The early warning on real recordings,** and on photos of real ground. The recordings and photos belong to others and are not in the project (`jetson_smart/REAL_SLIP.md`, `jetson_smart/WEBCAM_ALONE.md`).
- **All 10,460 landings.** They take over an hour. We run the smooth slopes, the bumps of 20 mm and the furrows with the dart's newest program. The old program's 414 of 880 is not run again.
- **The old launcher program** that shot 112 times without an order. Only the repaired one is in the project.
