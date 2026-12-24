# How long until the first button works?

CALCULATED by a program, not measured on a phone: Chromium with a processor 4 times slower and a line of 1.6 Mbit/s with 150 ms delay, pages packed as a web host does. 24 December 2026.
Do it again: `node scripts/phone_budget_test.js --table FILE`. It goes red above the limit.

| Page | Seconds until the first button works | Limit, s |
|---|---|---|
| Help page | 0.3 | 5 |
| Measuring page | 0.9 | 5 |
| Pull form | 0.3 | 5 |
| Wiring guide | 0.4 | 5 |
| Practice | 2.0 | 5 |
| Judges | 0.3 | 5 |
| Film shots | 0.5 | 5 |
| Morning page | 1.2 | 5 |
| Build it in 3D | 2.3 | 5 |
| Dart viewer | 1.5 | 5 |
| Website, index | 1.6 | 5 |
| Website, dart | 1.5 | 5 |
| Website, launcher | 1.7 | 5 |
| Website, films | 1.7 | 5 |
| Website, proof | 1.7 | 5 |
| Website, why | 1.6 | 5 |
| Website, build | 1.6 | 5 |
| Website, next | 1.7 | 5 |
| Website, try | 1.4 | 5 |
| Website, data | 1.4 | 5 |
| Website, story | 1.5 | 5 |

## What a phone loads before anybody touches the page

MEASURED in Chromium at 390 x 844, 24 December 2026, packed as a web host does, about 4 seconds on a fast line. The three heaviest things now wait:

| What | Before | Now | When it loads |
|---|---|---|---|
| Films page, the one minute film (3.1 MB) | 5.5 MB | 2.4 MB | when somebody presses play |
| Front page, the 3D film (3.9 MB) | 4.2 MB | 0.4 MB | with the first touch or scroll |
| Dart page, the 3D model (3.9 MB) | 4.7 MB | 0.8 MB | when somebody scrolls to it |

Not changed: help page 3.1 MB, Build it in 3D 2.7 MB (one file each, their buttons work long before the end), dart viewer 1.6 MB. All others are under 1 MB. On a computer the 3D film still loads at once.
