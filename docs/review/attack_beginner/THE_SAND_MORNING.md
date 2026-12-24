# The sand morning, played by a careful and a lazy reader

24 December 2026. Two programs (not people) got page 12 of the thin folder as it was, the safety page and a description: a club's sand court, 30 degrees at 8:00, a toy truck with wheels without spokes, a helper who had never seen the page. Results lay hidden in a file. **All on paper: minutes and slips are guesses.**

| | Careful | Lazy |
|---|---|---|
| Evening / morning | 165 min / 4.5 h | 80 min / 3.5 h (page: 3 to 3.5 h) |
| Helper's push | 0.57, written 0.6 | 0.53, but alone: it was the student's own push |
| Machine for a 3 kg rover | 1.9 + 0.57 = 2.47 "possible", with the rounded 0.6 it is 2.5 "none" | 0.95 + 0.53 = 1.48, possible |
| Push left out | 1.9: a clear "possible", too sure | the same answer |
| Locked divided by free | 1.93, yes | first divided the middles: 1.45, "no". Round by round: 1.53, "yes" |

| Hit by both | Now |
|---|---|
| The helper was not there in the evening | "The same helper this evening and tomorrow", first line of page 11 |
| Sticks and locks on wheels without spokes | how to tape them, a long end that sticks up |
| Sticks on after digging in: the lower tie is under the sand | on before |
| Slips blew away (the die said so, twice) | the order is printed over the table. Every order of locked and free stands there three times, the sticks stay on between two rounds: three times on and off, not six |
| "10 to 2 o'clock" is mirrored on the other side | "from the back to the front", to be read aloud |
| "A little faster than you pull": the rim goes 2.6 times as far | "the rim runs 10 cm while the cart goes 4" |
| "Film every pull" stood under "Short form" | step 1 |
| "2.5 or more = none" beside "2.1 to 2.9: too close" | three clear lines: under 2.1, between, over 2.9 |
| No place for the division | a row in the table |

## The formula is a table now, and it matters less than we thought

Page 11 has a table for 4 x (S - D) / D, worked out by the program that makes the page and checked by a test. CALCULATED from our guesses, 60,000 imagined mornings (`docs/next_version/which_ground/push_needed.py`): the answer about the machine is wrong in

| Helper's push | of 100 | |
|---|---|---|
| left out | 10.5 | nearly always too hopeful |
| 0.7 for everybody, our guess | 6.0 | |
| from the formula | 11.0 | mostly too strict: one step of the scale is 0.27 kg, and the factor 4 is only known as "1.5 to 5.5" |
| half way between the two | 6.3 | |

If the factor really is 4, the formula gets 5.8. If helpers push harder than we think (1.3), the 0.7 fails too (9.4), and only the dry run shows it. **So the dry run is worth it as a check "does the helper push the cart?", not as an exact number.** The rule on the page is unchanged. For the owner of the sand test: half way between own number and 0.7 is never the worst of the four in all ten variants.

## Two pages for the sand, and still 12

Page 11 was the four drill ends. They decide nothing before the hand-in (DOES_IT_DECIDE), and their long sheet has its own form (envelope 2, sheet 10). **Lost:** the short version of that form. Eleven pages would be possible, but then the sand page has letters under 12 points and none of the repairs above. Letters outdoors are 12 points or more now, `make.py` stops if not. The new pages were not played again.

## Played a second time, with the new pages 11 and 12

24 December 2026, two other fresh readers, invented numbers. Minutes are GUESSED by the readers.

| | careful | lazy |
|---|---|---|
| evening | 125 min | 80 min, no helper, no dry run |
| morning | 5 h 15 | 4 h 30 |
| printed order | worked | worked |
| machine | 2.7 kg, too close to call | 2.0 kg, "possible", but on a guessed push |

**What tripped them, and what is different now:** the sticks must stand at 10 o'clock before the wheels are locked (now a step on both pages). The morning ran past 10 o'clock (now: at 10 finish the round and stop, the missing rounds on the next dry morning). The practice pull is now a turned one. A guessed push must carry the word "guess" into the answer. "Too close to call" is now said to be the answer. The push table has a column for D 1.5. It already goes half way to our guess of 0.7 (see TURNED_DECIDES.md), and says "again" where the helper pushes the cart. The boxes stand in the order of pulling. Without spokes the wheels cost about an hour more, so page 11 says: best with spokes, or the printed cart.

**Not solved:** 18 pulls in 4 hours will be tight. The pages changed after this second play and nobody has played them again.
