# A second look at "58 of 100: build none"

24 December 2026. **Everything is calculated from guesses. Nobody has pulled anything.** 3 kg rover, dry level sand.

**The sum is right, but the sentence is easy to misread. "None 58" does not mean that no machine would work in 58 of 100 places. It means that our tests would say "do not build" in 58. In 33 of these 58 the scoop laid by hand or the small screw would have held.** Our pass marks are strict on purpose.

| Of 100 imagined places | None | Scoop by hand | Screw |
|---|---|---|---|
| The project's number: what our tests would say | 58 | 32 | 10 |
| **My own tree: what would really hold** | **35** | **34** | **31** |
| The same tree, with the pass marks of our tests | 58 | 31 | 11 |
| The project's own places: what would really hold | 27 | 56 | 17 |

"Really hold" = the anchor holds 1.5 times the pull needed, and the small winch can pull that much. "Really" is still only inside our sum.

**How blind was it?** Not fully. I knew the old answer and its table of inputs. I wrote and saved [my_tree.py](my_tree.py) before I opened the rules or the program. The third and fourth line came after reading [RULES.md](../RULES.md), one step at a time ([bridge.txt](bridge.txt)).

## Which inputs move it most

![Three bars: does the scoop dig in 53 to 86, pull with turning wheels 40 to 74, what the scoop holds 48 to 73](three_bars.png)

| Input | "None" goes from 58 to | Where it comes from |
|---|---|---|
| The scoop digs in, 100 or 10 of 100 times | 53 or 86 | **calculated,** from a guess how a hand lays it down |
| Pull with turning wheels, 0.2 or 0.6 of the weight | 40 or 74 | **guess.** Others measured single wheels, nobody we found a dug in rover |
| The scoop holds 40 % more or 30 % less | 48 or 73 | **calculated** |
| The screw at its depth, twice or a quarter (the low sum) | 52 or 63 | calculated. The formula fits pulls of others, the depth is open |

**None of them was measured by us.** The two ends of each bar are my choice: about as far as our own ranges go.

## Which of our tests moves the answer most for each hour

| Test, before 15 January | Hours (guess) | Moves "none" by | For each hour |
|---|---|---|---|
| **Scoop in salt, line B** (page 9) | 1 | 6 points | **6** |
| Small red screw, first three tries | 1.5 | 7 | 5 |
| **Sand morning 1, turned wheels** (page 12) | 6 | **18** | 3 |
| Garden pulls, two mornings | 9 | 0 | 0 |
| Drill by hand | 3 | 0 | 0 |

If the scoop digs in only 50 of 100 times, line B moves 11 points in its hour. For line B I took the project's guess that the small scoop in salt does the same as the big one in sand in 80 of 100 cases. Printing is not counted.

**So: line B and the red screw first, they are cheap. But only the sand morning can turn the answer round.** The garden and the drill answer other questions. That fits [WHAT_WOULD_CHANGE_THE_ANSWER](../../../report/WHAT_WOULD_CHANGE_THE_ANSWER.md), where cart, screw and scoop are the three numbers.

## What a critical reader will say

1. **"Your 58 is made by your own pass marks."** True. The scoop must pass at 43 N, and the pull of this rover is 13 N in the middle. In 44 of 100 places the scoop misses that mark, in 34 the wheels miss theirs.
2. **"Then why so strict?"** Of the 42 places where the tests say "build", it would hold in 39. A wrong yes costs weeks, a wrong no costs an idea. That is a choice, not a result.
3. **"Do you even need a machine there?"** In 6 of 100 places the rover needs under 0.05 of its weight. It nearly drives out by itself.
