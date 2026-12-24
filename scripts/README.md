# Small helpers

- **What it is:** programs for the whole project, not for one machine. **State:** in use.
- **How to start one:** at the top of the project, as in the table.

| You want to | Type | What it proves, and what not |
|---|---|---|
| fetch only the files you need | the line on [START_HERE](../docs/build/START_HERE.md), it runs `get.sh` | the files are complete. Tried on Linux, not yet on a real Mac or Jetson |
| know what a test result means | `python3 scripts/after_a_test.py FILE`, more in [AFTER_A_TEST.md](AFTER_A_TEST.md) | it judges your numbers by the rules fixed before. It cannot see if you measured well |
| find broken links | `python3 scripts/check_links.py` | every link in a page leads to a file. Not that the page is right |
| run every test | `scripts/check_all.sh`, about 75 minutes, needs the whole project | the programs do what their tests ask. Not that the machine works |
| try the phone pages | `node scripts/phone_budget_test.js`, `node scripts/touch_3d_test.js`, `python3 scripts/webkit_phone_test.py` | they open and react in a pretended phone. No real phone was used |

`after_a_test_invented.py` makes invented results, only to try the program. `make_site.py` makes the page of an older launcher.
