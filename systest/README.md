# Whole missions on a computer

- **What it is:** the three real programs (launcher, dart, rover's computer) play a whole mission together. Motor, springs, line, dart and ground are only sums in the computer. **State:** 23 of 23 missions passed on 24 December 2026, with launcher program 3.0.8 and dart program 5.0: 22 to the end, and one stops on purpose, because nobody saw the shot. Next to the run with 4.7: [mission by mission](results/COMPARED.md).
- **How to start it:** at the top of the project, on Linux or a Mac, with a C++ compiler and Python with numpy, opencv-python-headless and pyserial:

```bash
python3 systest/again.py                          # a new program came: all 23 again, and what is different, 45 minutes (25 with -n 4 behind it)
python3 systest/again.py --minutes 9              # the same in small parts: type it again until it is done
python3 systest/again.py --real-time -n 4         # the same with the launcher at its true speed, 40 minutes
python3 systest/known_gaps.py                     # three weak places, known and not repaired: how far off are they? 20 minutes
python3 systest/again.py --check                  # did a program change since the last run? one second
python3 systest/harness.py --scenario nominal     # one mission, about 3 minutes
sh systest/batch.sh 2                             # all 23, 40 to 50 minutes
sh systest/stop_all.sh                            # stop them
```

- **What it proves:** the programs understand each other, also when the power goes, a wire comes out or the dart does not hold.
- **What it does not prove:** that the machine works. No real motor, spring, soil or dart is in it.

All missions and what earlier rounds found: [REPORT.md](REPORT.md).
