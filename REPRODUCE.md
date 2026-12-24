# Can you get the same numbers?

Try it. One command runs the calculations behind the numbers in `docs/report` (report, short report, papers) and the tests of the programs, and says for each: **same**, **differs**, or **can not run here because**. Nothing of this project has been fired or tested in soil. So this shows only that the sums are what we say they are. It does not show that they are true.

## What you need

- Linux or a Mac. It was tried on Linux only.
- Python 3.11, 3.12 or 3.13, `git`, `make`, a C and a C++ compiler (`gcc` and `g++`, on a Mac: `xcode-select --install`).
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

It took 28 minutes on 4 cores of 2.1 GHz, and about 2 minutes more the first time, for the packages. At the end a table stands on the screen and in `.reproduce/RESULT.md`.

| Only a part, or more | |
|---|---|
| `sh scripts/run_all_checks.sh all` | also calculations that no number of the reports hangs on, long tests of old drawing tools, and tests of our web pages. Those need `playwright` with its Chromium |
| `sh scripts/run_all_checks.sh sums` | the calculations and the numbers of the reports |
| `sh scripts/run_all_checks.sh tests` | the tests of the programs |
| `sh scripts/run_all_checks.sh kedge/soil` | every line of `scripts/reproduce/jobs.txt` with these words |
| `JOBS=2 sh scripts/run_all_checks.sh` | on 2 cores |

It installs its packages into `.reproduce/`, not into your computer. It works on copies, the project's own files stay as they are, and it checks that at the end. It loads packages from pypi.org and npmjs.org. **It sends nothing.** Delete `.reproduce/` and nothing is left.

## What counts as the same

- A saved result and the new one are compared number by number. The last printed digit may move by one, large numbers by one in a thousand. Another processor rounds in another way.
- Then the sentences of the reports are built again out of the **new** results and must stand in the report word for word (`scripts/reproduce/ledger.py`).
- Every number that no program makes again goes on a list with its source: `.reproduce/NOT_REMADE.md`, a copy is [scripts/reproduce/NOT_REMADE.md](scripts/reproduce/NOT_REMADE.md). Such numbers were measured by others, counted while reading, guessed, chosen, or read off a drawing.

## What came out on 24 December 2026

234 jobs. 77 calculations gave the saved numbers, 28 have nothing saved to compare with, 1 gave another number (the landing in the table below), 1 could not run. 127 tests, 7 of them failed at the first go: two were too slow beside the other jobs, two missed a new page that was not yet stored in git, one needed a package that is not on the list, and two saw a print file while a calculation was writing it. The causes are repaired. All seven pass when run again; the whole check was not run a second time.

In the long report, the short report and the papers 103 pieces of text were built again out of new results. These did not come out the same:

| It says | The program says now | Why |
|---|---|---|
| upright after 1409 of 1410 landings (short report: 639 of 640 on slopes) | 1410 of 1410 (640 of 640) | one landing on a 12 degree slope slides away on one computer and stands on another. Such a landing hangs on the last digits |
| rover program: 579 fast and 29 slow tests; dart program: 416 checks | 701 and 32; 430 | tests were added later, all pass |

**A saved result older than its program** is found by a test now: `docs/build/test_saved_results.py`. For 115 calculations `scripts/reproduce/saved_from.json` remembers from which files the result was made. When one of them is changed, the calculation is run again, and other numbers turn the test red. `python3 scripts/reproduce/fresh.py changed` shows them, with `--take` it saves them. Then every paper that says the old numbers has to be corrected. On 24 December the sums of the shot on the rover (`docs/rover/sums`) and `base/out/d51/physics/motor_chain.json` were behind, from the time before the springs became weaker, and were made again. Three outputs under `docs/next_version/set_before` are still behind and are not watched.

## What can not run here

- **Drawings and print files.** They need CAD programs and a slicer. So sizes, masses out of the drawing, print times and plastic are read, not made again.
- **The early warning on real recordings,** and on photos of real ground. The recordings and photos belong to others and are not in the project (`jetson_smart/REAL_SLIP.md`, `jetson_smart/WEBCAM_ALONE.md`).
- **All 10,460 landings.** They take over an hour. We run the smooth slopes, the bumps of 20 mm and the furrows with the dart's newest program. The old program's 414 of 880 is not run again.
- **The old launcher program** that shot 112 times without an order. Only the repaired one is in the project.
