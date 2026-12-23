# What is in the clean copy, and what stays out

Made by make_clean_copy.py --list, state of the project on 23 December 2026. Do not change it by hand.

| Part | Files | Size |
|---|---|---|
| report | 36 | 4.0 MB |
| paper | 56 | 5.6 MB |
| build | 90 | 33.1 MB |
| print | 234 | 96.8 MB |
| drawings | 240 | 5.1 MB |
| programs | 201 | 2.8 MB |
| testkit | 96 | 3.9 MB |
| safety | 19 | 1.0 MB |
| website | 234 | 44.8 MB |
| licences | 1 | 0.0 MB |
| **all** | **1207** | **197 MB** |

## In

| Part | Files | Number | Size | Why |
|---|---|---|---|---|
| report | `docs/report/GrappStar_Report.md` | 1 | 0.07 MB | the engineering report |
| report | `docs/report/GrappStar_Report.pdf` | 1 | 1.89 MB | the same, to read and print |
| report | `docs/report/fig/*` | 22 | 1.95 MB | its figures |
| report | `docs/review/second_sums.md` | 1 | 0.02 MB | the physics worked out a second time |
| report | `docs/review/second_sums/*` | 11 | 0.05 MB | the programs of that second sum |
| paper | `docs/report/paper/QUESTION.md` | 1 | 0.00 MB | frame for a paper about printed screws: the question |
| paper | `docs/report/paper/PREREGISTRATION.md` | 1 | 0.01 MB | the rules, fixed before the test |
| paper | `docs/report/paper/RELATED_WORK.md` | 1 | 0.01 MB | what others published |
| paper | `docs/report/paper/paper/*` | 7 | 0.33 MB | the paper with gaps where numbers are missing |
| paper | `docs/report/paper/experiment/*` | 19 | 0.07 MB | the programs of the experiment |
| paper | `docs/report/paper/experiment/pins/*` | 6 | 4.68 MB | the test screws to print |
| paper | `docs/report/paper/experiment/invented/*` | 6 | 0.01 MB | made up numbers that only try the program |
| paper | `docs/report/paper/experiment/invented_results/*` | 15 | 0.45 MB | its answer to the made up numbers |
| build | `docs/build/ELECTRONICS_BUILD.md` | 1 | 0.10 MB | wires, parts and first tests |
| build | `docs/build/SYSTEM_ELECTRICAL.md` | 1 | 0.01 MB | who is wired to whom |
| build | `docs/build/system_electrical.*` | 3 | 0.28 MB | its diagram |
| build | `docs/build/electronics/*` | 10 | 1.42 MB | diagrams of the three systems |
| build | `docs/build/Wiring_Cheat_Sheet_*.pdf` | 2 | 0.12 MB | wiring on one page each |
| build | `docs/build/wire_guide_launcher.html` | 1 | 0.28 MB | the launcher's wires, one a page |
| build | `kedge/out37/review/boards.png` | 1 | 0.24 MB | a picture in it |
| build | `docs/build/MEASURE_LIST.md` | 1 | 0.01 MB | what must be measured |
| build | `docs/build/TEST_PLAN.md` | 1 | 0.01 MB | tests from the table to the garden |
| build | `docs/rover/ROVER_FIT.md` | 1 | 0.02 MB | launcher and rover as one machine |
| build | `docs/rover/MOUNTING_SHEET.*` | 2 | 0.31 MB | how it is fixed, and the tipping test |
| build | `docs/rover/low_eye.svg` | 1 | 0.07 MB | its picture |
| build | `docs/rover/sums/*` | 44 | 0.32 MB | the sums behind it |
| build | `docs/media/*.jpg` | 17 | 8.71 MB | pictures, made by the computer |
| build | `docs/media/*.png` | 2 | 5.39 MB | pictures, made by the computer |
| build | `docs/media/*.webp` | 1 | 0.57 MB | the dart turning |
| build | `docs/media/film/cut60.mp4` | 1 | 15.29 MB | one minute of film, made by the computer |
| print | `base/print_sets/*` | 23 | 20.17 MB | the launcher: plates and picture books |
| print | `base/print_sets/ready/*` | 19 | 7.83 MB | the same plates with every setting inside |
| print | `base/print_sets/pictures/**` | 18 | 2.69 MB | pictures of the plates |
| print | `base/stages/**` | 89 | 18.27 MB | the launcher in small steps, each with a test |
| print | `kedge/pack_v38/*` | 42 | 40.79 MB | the dart: plates, single parts, sheets |
| print | `kedge/pack_v38/coupon/**` | 35 | 6.39 MB | its fit test |
| print | `kedge/pack_v38/pictures/**` | 8 | 0.70 MB | what lies on which plate |
| drawings | `base/spec/D51.md` | 1 | 0.02 MB | how the launcher works |
| drawings | `base/spec/ASSUMPTIONS.md` | 1 | 0.01 MB | what was guessed |
| drawings | `base/spec/params.py` | 1 | 0.07 MB | all sizes of the launcher |
| drawings | `base/spec/ref/**` | 4 | 0.50 MB | reference shapes |
| drawings | `base/cad/**/*.py` | 90 | 1.43 MB | the launcher's drawings are programs |
| drawings | `base/tools/**` | 72 | 2.12 MB | tools that check and draw it |
| drawings | `base/physics/*.py` | 39 | 0.32 MB | throw, winch, strength |
| drawings | `base/out/d51/physics/*` | 7 | 0.04 MB | the numbers they give |
| drawings | `base/run_all.sh` | 1 | 0.01 MB | makes the launcher again |
| drawings | `kedge/kedge_v37.py` | 1 | 0.20 MB | the dart's drawing is a program |
| drawings | `kedge/edgefix37.py` | 1 | 0.01 MB | used by it |
| drawings | `kedge/roundoff37.py` | 1 | 0.01 MB | used by it |
| drawings | `kedge/meshstep.py` | 1 | 0.00 MB | used by it |
| drawings | `kedge/edges_fix37.json` | 1 | 0.25 MB | used by it |
| drawings | `kedge/requirements.txt` | 1 | 0.00 MB | Python packages for the drawings |
| drawings | `kedge/soil/*` | 18 | 0.07 MB | how the hold in soil was calculated |
| programs | `firmware/**` | 60 | 0.97 MB | the two small computer boards, with their tests |
| programs | `jetson/*` | 8 | 0.07 MB | the rover's computer: how to start it |
| programs | `jetson/calib/*` | 1 | 0.00 MB | what one camera was measured to |
| programs | `jetson/docs/*.md` | 3 | 0.07 MB | how to set it up, how the program is built |
| programs | `jetson/docs/img/*` | 4 | 0.20 MB | pictures of these pages |
| programs | `jetson/grappstar/**` | 49 | 0.88 MB | the program |
| programs | `jetson/setup/*` | 6 | 0.03 MB | installing it |
| programs | `jetson/tests/**` | 55 | 0.44 MB | its tests |
| programs | `jetson/tools/**` | 4 | 0.02 MB | the simulated launcher for the tests |
| programs | `kedge/fw/jetson/kedge_client.py` | 1 | 0.01 MB | an older client, used by one test of the dart |
| programs | `systest/**` | 10 | 0.11 MB | whole missions with all three programs |
| testkit | `testkit/**` | 96 | 3.93 MB | tests with things found at home |
| safety | `docs/safety/*_CARD*` | 10 | 0.61 MB | cards for the test days |
| safety | `docs/safety/HAZARD_ANALYSIS.*` | 2 | 0.09 MB | what can go wrong inside the machine |
| safety | `docs/safety/RISK_ASSESSMENT.*` | 2 | 0.06 MB | risk form, a draft for an adult to check |
| safety | `docs/safety/THROWN_POINTS.*` | 2 | 0.05 MB | how far a broken off point can fly |
| safety | `docs/safety/thrown_points.py` | 1 | 0.00 MB | its sum |
| safety | `docs/safety/img/*` | 2 | 0.20 MB | pictures of the cards |
| website | `site/*.html` | 10 | 0.17 MB | the website, opens with a double click |
| website | `site/app/**` | 16 | 6.09 MB | its moving parts |
| website | `site/css/**` | 5 | 0.16 MB | its look, and the licence of the letters |
| website | `site/js/**` | 24 | 0.22 MB | its programs |
| website | `site/media/**` | 90 | 27.55 MB | its pictures and films |
| website | `site/papers/**` | 46 | 4.91 MB | the sheets it shows |
| website | `site/scene/**` | 38 | 5.71 MB | the source of the 3D scene |
| website | `site/src/check.py` | 1 | 0.01 MB | looks for broken links in it |
| website | `site/src/bundle.py` | 1 | 0.01 MB | used by check.py |
| website | `site/src/edges/*` | 3 | 0.01 MB | used by it |
| licences | `kedge/vendor/package/LICENSE` | 1 | 0.00 MB | licence of three.js, the only foreign program inside |

## Out

Everything that is not on the list. Sorted by folder:

| Folder | Files | Size | What it is |
|---|---|---|---|
| `docs/next_version` | 755 | 77.9 MB | studies of the next machine: another project, still changing every day |
| `docs/student` | 49 | 22.3 MB | the builder's own envelopes, copies of sheets |
| `docs/learn` | 32 | 3.6 MB | practice for the team |
| `docs/classpack` | 38 | 7.2 MB | sheets for a school lesson |
| `docs/build` | 202 | 21.1 MB | daily plans and the long guide, written to one person, with links to private pages |
| `docs/media` | 97 | 124.8 MB | the single films and the programs that made them; the one minute film is in |
| `docs/report` | 51 | 27.2 MB | plans for filming and for the next weeks |
| `docs/review` | 209 | 3.1 MB | reviews of single days; the second sums are in |
| `docs/safety` | 5 | 0.1 MB | two letters that need a parent's own words |
| `kedge` | 6049 | 4968.8 MB | old darts, and everything the drawing program makes again |
| `base` | 720 | 349.0 MB | old launchers, and everything the drawing program makes again |
| `render` | 70 | 55.1 MB | film of an older version |
| `jetson_smart` | 49 | 5.4 MB | a first try at a smarter rover, not part of this machine |
| `site` | 15 | 0.2 MB | the programs that build the website |
| `scripts` | 12 | 0.1 MB | tools for the team |
| `jetson` | 2 | 1.3 MB | an old report and an old printed guide |
| everything else | 157 | 34.6 MB | working notes, old plans and old files |
| **all** | **8512** | **5702 MB** | and the whole git history |
