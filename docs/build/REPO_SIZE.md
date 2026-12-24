# Why the project is so big, and what would make it small

State of 24 December 2026. MEASURED on the newest files, except where it says CALCULATED. MB means million bytes. Nothing was deleted and no history was changed: that is the owner's decision.

## What a copy costs

The minutes are CALCULATED from the size, for a line that really gives 20 or 100 Mbit per second.

| What you fetch | Download, MB | On the disk, MB | Minutes at 20 | Minutes at 100 |
|---|---|---|---|---|
| everything, one branch, with its history | 4370 | 10500 | 29 | 6 |
| the big files of Git LFS on top (9 files) | 1231 | 2460 | 8 | 2 |
| only the newest state (`--depth 1`) | 1860 | 8010 | 12 | 2.5 |
| only the newest contents (`--filter=blob:none`) | 1880 | 8080 | 13 | 2.5 |
| all papers (`docs`), newest state | 300 | 710 | 2 | 0.4 |
| **`scripts/get.sh mac`** | **276** | **740** | **1.8** | **0.4** |
| **`scripts/get.sh jetson`** | **8** | **24** | **under 0.1** | **under 0.1** |

The first four rows also write about 11 000 files, that takes long on a small computer. The usual command also fetches the big files of Git LFS if that program is installed.

## Where the size comes from

- The folder `kedge` holds 5156 of the 6125 MB of today's files. Most of it are finished drawings of old darts, v29 to v36.
- The same drawing often lies here three times: in `out..`, in `pack_v..` and in `dist_v..`, and a fourth time inside a zip.
- Every new zip is stored whole in the history. All versions of the folders `dist_v..` together take 1906 of the 4364 MB of the history.

## What a smaller project would need

| Step | Touches the history? | What it gives |
|---|---|---|
| 0. Fetch only the folders you need (`scripts/get.sh`) | no | done: 8 MB and 276 MB |
| 1. No new file over 20 MB (`test_no_new_big_files.py`) | no | it does not grow so fast any more |
| 2. Take the old darts out of the newest state: `dist_v29` to `dist_v37`, `out29` to `out36`, `pack_v29` to `pack_v36`, `pack_gs` | no, they stay in the history | the newest state shrinks from 6125 to 1717 MB, a fetch with `--depth 1` from 1860 to about 800 MB (CALCULATED). First check which papers and tests read them |
| 3. Rewrite the history without the folders `dist_v..`, `out..`, `pack_v..` and `pack_gs` | **yes** | the whole history shrinks from 4364 to about 1790 MB (CALCULATED). Every address of an old state changes, every copy has to be fetched again |

Before step 2 or 3 the old darts belong in one zip in a safe place. "Made again with" below is read from the programs. Nobody has run them for the old darts again, so nobody knows if they still give the same files.

## The 40 biggest files today

| | MB | File | Made again with |
|---|---|---|---|
| 1 | 54.5 | `kedge/dist_v37/KEDGE_v37/step/drill_leg_R_auger.step` | `kedge/make_dist37.sh` |
| 2 | 54.5 | `kedge/out37/drill_leg_R_auger.step` | `kedge/run_all37.sh` |
| 3 | 54.3 | `kedge/dist_v37/KEDGE_v37/step/drill_leg_L_auger.step` | `kedge/make_dist37.sh` |
| 4 | 54.3 | `kedge/out37/drill_leg_L_auger.step` | `kedge/run_all37.sh` |
| 5 | 51.6 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | `kedge/make_dist37.sh` |
| 6 | 51.3 | `kedge/dist_v34/KEDGE_v34/step/drill_leg_L_auger.step` | `kedge/make_dist.sh` |
| 7 | 51.3 | `kedge/out34/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 8 | 51.3 | `kedge/pack_v34/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 9 | 51.3 | `kedge/dist_v34/KEDGE_v34/step/drill_leg_R_auger.step` | `kedge/make_dist.sh` |
| 10 | 51.3 | `kedge/out34/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 11 | 51.3 | `kedge/pack_v34/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 12 | 51.3 | `kedge/dist_v33/KEDGE_v33/step/drill_leg_R_auger.step` | `kedge/make_dist.sh` |
| 13 | 51.3 | `kedge/dist_v35/KEDGE_v35/step/drill_leg_L_auger.step` | `kedge/make_dist.sh` |
| 14 | 51.3 | `kedge/out33/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 15 | 51.3 | `kedge/out35/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 16 | 51.3 | `kedge/pack_v33/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 17 | 51.3 | `kedge/pack_v35/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 18 | 51.3 | `kedge/dist_v33/KEDGE_v33/step/drill_leg_L_auger.step` | `kedge/make_dist.sh` |
| 19 | 51.3 | `kedge/dist_v35/KEDGE_v35/step/drill_leg_R_auger.step` | `kedge/make_dist.sh` |
| 20 | 51.3 | `kedge/out33/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 21 | 51.3 | `kedge/out35/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 22 | 51.3 | `kedge/pack_v33/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 23 | 51.3 | `kedge/pack_v35/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 24 | 49.5 | `kedge/dist_v36/KEDGE_v36/step/drill_leg_L_auger.step` | `kedge/make_dist36.sh` |
| 25 | 49.5 | `kedge/out36/drill_leg_L_auger.step` | `kedge/run_all36.sh` |
| 26 | 49.5 | `kedge/dist_v36/KEDGE_v36/step/drill_leg_R_auger.step` | `kedge/make_dist36.sh` |
| 27 | 49.5 | `kedge/out36/drill_leg_R_auger.step` | `kedge/run_all36.sh` |
| 28 | 45.3 | `kedge/dist_v33/KEDGE_v33_build_pack.zip` | `kedge/make_dist.sh` |
| 29 | 43.7 | `kedge/dist_v33/KEDGE_v33/step/foot_auger.step` | `kedge/make_dist.sh` |
| 30 | 43.7 | `kedge/out33/foot_auger.step` | `kedge/run_all.sh` |
| 31 | 43.7 | `kedge/pack_v33/foot_auger.step` | `kedge/run_all.sh` |
| 32 | 38.1 | `kedge/dist_v32/KEDGE_v32/step/drill_leg_R_auger.step` | `kedge/make_dist.sh` |
| 33 | 38.1 | `kedge/out32/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 34 | 38.1 | `kedge/pack_v32/drill_leg_R_auger.step` | `kedge/run_all.sh` |
| 35 | 38.1 | `kedge/dist_v32/KEDGE_v32/step/drill_leg_L_auger.step` | `kedge/make_dist.sh` |
| 36 | 38.1 | `kedge/out32/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 37 | 38.1 | `kedge/pack_v32/drill_leg_L_auger.step` | `kedge/run_all.sh` |
| 38 | 37.6 | `kedge/dist_v35/KEDGE_v35_build_pack.zip` | `kedge/make_dist.sh` |
| 39 | 37.3 | `kedge/dist_v34/KEDGE_v34_build_pack.zip` | `kedge/make_dist.sh` |
| 40 | 36.6 | `kedge/dist_v32/KEDGE_v32_build_pack.zip` | `kedge/make_dist.sh` |

## The ten biggest: who makes them, who reads them

Searched on 24 December 2026 in all programs, papers and pages (grep). They are only four different drawings and one zip. Copies in `dist_v..`, `out..` and `pack_v..` are the same byte for byte, checked by their checksums. The drill of v34 also lies a third time in `pack_v34`, places 8 and 11.

| Files | Written by | Read today by |
|---|---|---|
| 2 and 4: the two drills of v37 in `out37` | `kedge/kedge_v37.py`, started by `run_all37.sh` | `stepcheck37.py`, which tests all drawings of `out37`, and `make_dist37.sh`, which copies them. Both run only when v37 is made again. No paper, page or test names them |
| 1 and 3: the same two in `dist_v37` | `make_dist37.sh` copies them out of `out37` | only `make_dist37.sh` itself, for its two zips |
| 5: `KEDGE_v37_build_pack.zip` | `make_dist37.sh` | nobody. No paper, page or program names the file |
| 7 and 10: the two drills of v34 in `out34` | `kedge/kedge_v34.py`, started by `run_all.sh` | only `pack.py`, which copies them to `pack_v34`. Other files of `out34` are still read: `base/cad/parts/launch_dartmesh.py` takes its shapes, `docs/report/make_report.py` a picture |
| 6 and 9: the same two in `dist_v34` | `make_dist.sh` copies them out of `pack_v34` | only `make_dist.sh` itself, for its zips |

So taking out whole old folders would break at least two programs. Taking out only these ten files breaks nothing that runs today; whoever makes v34 or v37 again starts with the first program and gets them anew.

## The 40 files that take the most room in the history

"Room" is what one version of the file takes there. The same name comes more than once: these are different versions. Git may pack them a little differently next time.

| | MB | Room, MB | File | This version still here today? | Made again with |
|---|---|---|---|---|---|
| 1 | 58.9 | 58.7 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 2 | 57.4 | 57.1 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 3 | 52.9 | 52.6 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 4 | 52.3 | 52.0 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 5 | 51.6 | 51.3 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 6 | 51.5 | 51.2 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 7 | 45.3 | 45.2 | `kedge/dist_v33/KEDGE_v33_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 8 | 44.8 | 44.6 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 9 | 44.3 | 44.1 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 10 | 39.8 | 39.4 | `kedge/dist_v37/KEDGE_v37_build_pack.zip` | only in the history | `kedge/make_dist37.sh` |
| 11 | 37.6 | 37.4 | `kedge/dist_v35/KEDGE_v35_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 12 | 37.3 | 37.2 | `kedge/dist_v34/KEDGE_v34_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 13 | 36.7 | 36.6 | `kedge/dist_v34/KEDGE_v34_build_pack.zip` | only in the history | `kedge/make_dist.sh` |
| 14 | 36.6 | 36.4 | `kedge/dist_v32/KEDGE_v32_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 15 | 35.8 | 35.7 | `kedge/dist_v36/KEDGE_v36_build_pack.zip` | yes | `kedge/make_dist36.sh` |
| 16 | 35.7 | 35.6 | `kedge/dist_v36/KEDGE_v36_build_pack.zip` | only in the history | `kedge/make_dist36.sh` |
| 17 | 35.2 | 35.2 | `kedge/dist_v33/KEDGE_v33_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 18 | 34.4 | 34.3 | `kedge/dist_v32/KEDGE_v32_build_pack.zip` | only in the history | `kedge/make_dist.sh` |
| 19 | 33.6 | 33.5 | `kedge/dist_v32/KEDGE_v32_build_pack.zip` | only in the history | `kedge/make_dist.sh` |
| 20 | 27.8 | 27.7 | `kedge/dist_v31/KEDGE_v31_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 21 | 27.5 | 27.5 | `kedge/dist_v32/KEDGE_v32_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 22 | 26.9 | 26.9 | `kedge/dist_v32/KEDGE_v32_assembly_folded_STEP.zip` | only in the history | `kedge/make_dist.sh` |
| 23 | 26.5 | 26.4 | `kedge/dist_v35/KEDGE_v35_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 24 | 26.4 | 26.4 | `kedge/dist_v34/KEDGE_v34_assembly_folded_STEP.zip` | only in the history | `kedge/make_dist.sh` |
| 25 | 26.4 | 26.3 | `kedge/dist_v34/KEDGE_v34_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 26 | 26.2 | 26.2 | `kedge/dist_v32/KEDGE_v32_assembly_folded_STEP.zip` | only in the history | `kedge/make_dist.sh` |
| 27 | 26.1 | 26.0 | `kedge/dist_v37/KEDGE_v37_STEP.zip` | only in the history | `kedge/make_dist37.sh` |
| 28 | 26.1 | 26.0 | `kedge/dist_v30/KEDGE_v30_build_pack.zip` | yes | `kedge/make_dist.sh` |
| 29 | 26.0 | 26.0 | `kedge/dist_v37/KEDGE_v37_STEP.zip` | only in the history | `kedge/make_dist37.sh` |
| 30 | 25.9 | 25.9 | `kedge/dist_v34/KEDGE_v34_assembly_folded_STEP.zip` | only in the history | `kedge/make_dist.sh` |
| 31 | 24.9 | 24.9 | `kedge/dist_v30/KEDGE_v30_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 32 | 22.3 | 22.3 | `kedge/dist_v31/KEDGE_v31_assembly_folded_STEP.zip` | yes | `kedge/make_dist.sh` |
| 33 | 20.5 | 20.5 | `kedge/dist_v37/KEDGE_v37_STL_3MF.zip` | only in the history | `kedge/make_dist37.sh` |
| 34 | 19.0 | 19.0 | `kedge/dist_v37/KEDGE_v37_STL_3MF.zip` | only in the history | `kedge/make_dist37.sh` |
| 35 | 18.8 | 18.1 | `docs/report/rough_cut/rough_cut_4_minutes.mp4` | only in the history | `docs/report/rough_cut/rough_cut.py` |
| 36 | 18.8 | 18.1 | `docs/report/rough_cut/rough_cut_4_minutes.mp4` | only in the history | `docs/report/rough_cut/rough_cut.py` |
| 37 | 35.7 | 16.6 | `kedge/dist_v36/KEDGE_v36_build_pack.zip` | only in the history | `kedge/make_dist36.sh` |
| 38 | 15.9 | 15.7 | `base/out/d51/pack/grappstar_d51_print_pack.zip` | yes | `base/tools/d51_pack.py` |
| 39 | 15.7 | 15.5 | `base/out/d51/pack/grappstar_d51_print_pack.zip` | only in the history | `base/tools/d51_pack.py` |
| 40 | 15.4 | 15.4 | `docs/media/film/cut60.mp4` | yes | `docs/media/src/cut60.py` |

## get.sh on a Mac: what was tried and what was not

Nobody of us has a Mac. Tried on Linux with the Mac's bash 3.2.57 (built from its source), the awk that macOS uses, and busybox in place of the GNU tools: the whole real download for the Mac, and all tests of `scripts/test_get.py` (`GET_PATH=FOLDER`). The options of xargs, pgrep, ps, cp and paste were compared with the FreeBSD manuals.

**Changed for the Mac:** no `mktemp` without a name, everything byte by byte (`LC_ALL=C`), files of the Finder (`.DS_Store`) are not "somebody's files", folder names with a blank stand in quotes.

**Never tried on a real Mac:** the window of `xcode-select --install`, `ps` and `pgrep` of macOS itself, Apple's own git, a disk that does not tell big from small letters (the project has no two files that differ only there), the `open` lines at the end, and pasting the line into zsh.
