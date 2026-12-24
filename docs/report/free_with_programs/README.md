# Notice slip, stop, creep back, give up: a small program for a rover club

24 December 2026. **It does not free a rover that sits deep, and nobody has tried it in sand.** It was tried on made up rovers only. What it is for: the wheels are off early, and nobody digs on.

| You give it, about 10 times a second | It answers |
|---|---|
| how fast you ask the wheels to turn | **go** |
| how far the rover **really** came since the last time | **stop**: wheels off |
| the motor current, if you have it | **creep back**: 4 cm of rim at 4 cm a second, only after a person said that the way behind is free |
| a person's "the way behind is free" | **give up**: two pushes for nothing. Rope, hand or spade |

```python
from slip_back import SlipBack
s = SlipBack()
a = s.update(t, wheel_speed, moved_m, current_a, way_behind_free)
print(a.word, a.speed, a.why)        # a.speed: what your program should tell the wheels
```

**The hard part is yours: how far did it really come?** The driven wheels can not tell, they are the ones that slip. A camera on the ground can, or a small wheel that only rolls along. Straight driving only.

## Five made up cases

![What the program says over 40 seconds](cases.png)

"It happens" at 8 seconds, at 15 cm a second. 200 runs each, with a current meter (all: [cases.txt](cases.txt)):

| Case | Wheels off | End |
|---|---|---|
| Firm ground | never | drives on |
| Digs in within 1.5 s, comes out backwards | after 1.2 s, longest 1.4 | back one rover length, 30 cm |
| Digs in, does not come out | after 1.2 s, longest 1.4 | gives up after two pushes |
| A bump holds it for 0.2 s | never | drives on |
| **A bump holds it for 0.5 s** | **always, after 0.2 s: a false alarm** | goes back 30 cm for nothing, about 17 s lost |

- Whether the rover comes out backwards was **set by us** in each case. The table shows what the program does, not what sand does.
- **1.2 seconds may be too late.** At 15 cm a second the rim runs 18 cm in that time, 0.6 turns of a 9.5 cm wheel. For wheels with ribs our sums put the point of no return at 0.1 to 0.2 turns ([sums](../../next_version/who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md)). Driving slowly helps more than a faster program.
- **The false alarm is the price** for stopping at once. The current does not help here: a bump raises it too. When you see that it was only a bump, call `again()`.
- The current is a second witness. On real drives of a big robot in snow it cut false alarms from 4.1 to 1.0 in 10 minutes, and missed 3 more of 18 dig ins ([REAL_SLIP](../../../jetson_smart/REAL_SLIP.md)). Then a slower judge still finds the stuck rover, some seconds later.

## What is inside

[slip_back.py](slip_back.py) adds only the plain inputs and the current. The thinking is done by three parts that our own rover program uses too: `early.py`, `stuck.py` and `backout.py` in [jetson_smart](../../../jetson_smart/README.md). So take the whole project folder, and `pip install numpy opencv-python`. Our own program only warns a person. If you let yours switch the wheels, first try it with the wheels in the air, and keep a switch in your hand.

Again: `python3 cases.py` (also needs matplotlib). Tests: `cd jetson_smart`, then `python3 -m pytest tests/test_slip_back.py`.
