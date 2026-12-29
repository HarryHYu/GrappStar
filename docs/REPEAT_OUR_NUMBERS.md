# Repeat our numbers

**Twelve public numbers, recomputed by the project's own programs. Nothing was measured: these are sums and simulations.**

```bash
git clone --depth 1 --filter=blob:none -b dart-v1 https://github.com/harryhyu/grappstar && cd grappstar
python3 -m venv .venv && . .venv/bin/activate                  # Python 3.12 or 3.13
python3 -m pip install -r scripts/requirements_repeat.txt
python3 scripts/repeat_our_numbers.py                          # about 7 minutes on 4 cores; --quick: about 2
```

Each line says the new number, the number on the pages, **pass** or **differs**, and the page. The project's files stay as they are.

| What else you can run | Page |
|---|---|
| every calculation and program test, about 35 minutes | [REPRODUCE.md](../REPRODUCE.md) |
| the sums for your own pulls | [testkit](../testkit/README.md) |
| a pretend mission in your browser | [four lines](README_long.md#try-it-without-any-hardware) |

What worked and what did not on a clean machine: [the log of 29 December](test_runs/2026-12-29_clean_machine.md).
