# The programs of the small circuit boards

- **What lies here:** the programs for the board in the launcher, the board in the dart, and one small extra board. **State:** they pass their tests on a computer. Older versions ran on the bare boards on a table. None has moved a finished machine.
- **What is old:** nothing here. An older copy lies in `kedge/fw`: do not use it.
- **Where to begin:** with the page of the board in your hand.

| Board | Page | First test on the table |
|---|---|---|
| in the launcher | [base](base/README.md) | [BENCH_TEST.md](base/BENCH_TEST.md) |
| in the dart | [dart](dart/README.md) | [BENCH_TEST.md](dart/BENCH_TEST.md) |
| the extra board, one motor on a table | [set_before](set_before/README.md) | [EVENING_D.pdf](set_before/EVENING_D.pdf) |

Without a board: `sh firmware/base/test/run_tests.sh` and `sh firmware/dart/test/run_tests.sh` run the tests on a computer.
