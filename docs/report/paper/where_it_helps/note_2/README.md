# Draft of the second version of the paper

[paper.pdf](paper.pdf): "First lower the line, then strengthen the anchor". **Calculated from guesses, nothing tested.** The first version in [../note](../note/README.md) is unchanged.

**What changed:** the claim "a stronger anchor gives nothing" was too big. It is true only from about 45 cm up. At 18 cm twice the strength is worth at least as much as lowering the line to 8 cm. New: drag for climbing, a line that slopes to the anchor, tipping over the axle, a long nose (from `testkit/drive_back/NOSE.md`, simulated), and the plain statement that all three sets share one tipping rule.

Rules, written before the first run, with two dated additions after it: [RULES.md](RULES.md). Results: [new_numbers.txt](new_numbers.txt), [climb.txt](climb.txt). Part 3b (tipping over the axle) has no saved second program; its author ran a side check at three heights and got the same within 0.6.

Make it again, in this order: `python run.py`, `python climb.py`, `python figures.py`, `python build.py`, `node make.js`. Write only in `paper.src.html`.
