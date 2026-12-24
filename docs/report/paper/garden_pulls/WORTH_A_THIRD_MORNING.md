# Undecided after twelve rounds: is a third morning worth it?

24 December 2026. **Nothing has been pulled.** All odds are calculated ([third_morning.py](third_morning.py), fixed seed), hours are guesses.

**Short answer: only if the first two mornings came at least half way, and never before the drill test and the first sand morning are done.** Then the eight extra rounds decide in about 4 of 10 gardens. Under half way they decide in 6 of 100: that morning is lost.

## The odds, once step 1 has said "not decided"

| One pull scatters by | The third morning decides, if the thread counts fully or not at all | If the truth lies half way | Without a decision: we know the ratio to a factor of |
|---|---|---|---|
| 20 % | 58 of 100 | 32 | 1.16 instead of 1.23 |
| 28 % | 32 | 17 | 1.23 instead of 1.33 |
| 40 % | 16 | 10 | 1.35 instead of 1.50 |

You do not have to guess which line is yours. **The first two mornings show how near you came.** 0 means: the screw is no better than the middle stick and no worse than the thick one. 1 means: the range just touches 1.

| How near | Of 100 undecided gardens | A third morning decides in |
|---|---|---|
| under half way | 38 | **6 of 100** |
| half way or more | 62 | **41 of 100** |
| of these, three quarters or more | 27 | 56 of 100 |

`two_steps.nearness(...)` works it out.

## The same 2.5 to 3.5 hours, used for something else

| | Time | What you know afterwards | Chance of a clear answer | What hangs on it |
|---|---|---|---|---|
| **Drill by hand** | 20 minutes for the first four lines | if the drill gets in at all | our two sums say 29 and 62 of 100 gardens: nearly a coin, so every result teaches a lot | which of the three plans you follow |
| **Small screw, first hour** | 1 hour | if a small rover can set a screw | for a 3 kg rover we expect a no in 80 of 100 places | 13 % of the doubt about the next machine |
| **Sand, morning 1** | 3 to 3.5 hours | how much turning wheels help | **97 of 100** at 30 % scatter, if our guess of 2.9 times is right | both sand mornings together: 40 % of the doubt about the next machine. The cart paper |
| **Garden, third morning** | 2.5 to 3 hours | if the thread counts, by a step of 1.2 times | 41 of 100 at best guess, 6 if you were not half way | 0 % of the doubt about the next machine. One sentence in one paper |

**So the order is clear:** drill, first hour, sand morning 1. The third garden morning comes after them, if there is a free morning left.

## What speaks for it all the same

- It is the only one that makes *this* paper sharper. Even without a decision the range shrinks by more than a quarter.
- Everything lies ready: pieces, scale, place, two people who know the work by now.
- A plan that was kept to the end is worth more to a judge than a lucky number.

## The rule, in the plan since 24 December 2026, to be signed before the first pull

> **If step 1 is "not decided" and came at least half way, we pull rounds 41 to 48. If it came less than half way, we stop after round 12 and write "no clear difference in this ground".**

**Half way**, checked by hand: middle stick, ratio x low end of its range is 1 or more, **or** thick stick, ratio x high end is 1 or less. More in the [README](README.md).

This is safe: stopping early can only take away chances for a wrong yes, never add any. It costs 8 of 100 decisions that a third morning would have brought, and saves the morning in 38 of 100 undecided gardens. **It counts only if it is signed before the first pull.** Whoever decides afterwards whether to go on, by how much they like the number, has no rule at all.

**And if there is no time for a third morning?** Then write exactly that: "Step 2 was planned and not done, for lack of time." It is honest, and the paper can still be sent in.

*What these odds leave out:* rain, stones, tired arms, and that a third garden day has other soil. In the count each of three truths (full width, half way, only the core) and each of three scatters is equally likely. That is our choice, not a measurement.
