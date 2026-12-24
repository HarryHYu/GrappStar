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

## Played a third time: three places, three fresh readers

24 December 2026, on paper, invented kilos. All minutes are GUESSED by the readers, nobody was in the sand.

| | windy beach, people, dogs | river sand 3 x 4 m | the adult comes an hour late |
|---|---|---|---|
| whole rounds | 5 | 4 (room for 4, time for 5) | 4 |
| answer | too close to call | none, and strictly no pull: nobody had the owner's yes | none |
| one round | 33 to 43 min | about 34 min | 25 to 30 min |
| where it goes | turning over sand, sticks on and off | the same | the same, and one round done again for a forgotten pin |

**Six rounds fit in nobody's morning.** Five is the likely number. The rule "five count" was there already, so it stays.

| What went wrong | What is different now |
|---|---|
| Turned pull: one hand too many. The helper should hold the ruler and both sticks, and the sticks fall when the pins come out | ruler filmed first and laid down, the helper holds both cross sticks, only then the pins come out |
| Turned pull: for 4 seconds nobody watches the cord | **not solved.** Both look round before the count. With two people it stays so |
| Dogs, children, strangers: only "strangers: stop" | nobody within 10 steps (GUESSED), else no pull. In a pull: Stop, cord slack, wait |
| Is a stopped pull, or a forgotten pin, a new round? One reader lost 17 minutes and with them the fifth round | only this pull again, if it is seen at once. **My decision, made before any pull.** Stone or broken: the whole round, as before |
| Helper late: is a small pull alone allowed? | alone no digging and no pull |
| Owner's yes and cables asked on the evening of a holiday | "days before" on page 11, "ask its owner" on page 1, 30 December. Beach: ask the council, or look at the sign at the entrance |
| No word about the size of the place, or about using a lane twice | 4 m long, lanes 40 cm from middle to middle, an old lane turned over again counts (the long sheet always said "fresh or freshly loosened") |
| "Next dry morning": from the start or go on? | go on with the next round (as in SAND_ANSWERS) |
| Middle one of five rounds, and "5 of 6" with five | the third, and all five (as in the long sheet) |
| The packing list stood on the page for the morning, without pins, bottles, string, scissors, hats, plasters | on page 11, "Pack tonight", complete |
| Form in plastic: a pencil does not write on it. Wind takes it | form clipped on a board, the other pages in plastic |
| Wind takes the towel | knot it loosely |
| Scale shows the highest number only for seconds | say it aloud, the helper writes, the film hears it |
| Jar without a name, hot car, pins left in the sand | step 7, "Home" |

Every reader found the strong tape unused. It stays: it is there for a pin that breaks. Page 10 disturbed nobody and is unchanged. **Lost for this:** page 11 has smaller letters (10.6 points instead of 11.5). It is read at the table. The new pages were not played again.

## Is six rounds a wrong plan? Four are enough

CALCULATED from guesses, nobody has pulled ([four_rounds.py](../../next_version/which_ground/four_rounds.py), [four_rounds.txt](../../next_version/which_ground/four_rounds.txt)). The minutes are those of the three readers.

| Of 100 mornings, done are at least | 4 rounds | 5 | 6 |
|---|---|---|---|
| three pulls a round, as it was | 92 | 70 | 31 |
| the same, helper one hour late | 44 | 5 | 0 |
| two pulls a round, locked and turned | 99 | 97 | 89 |
| the same, helper one hour late | 87 | 63 | 31 |
| **only turned, locked first and last: the page now** | 100 | 100 | 100 |
| **the same, helper one hour late** | 100 | 98 | 94 |

| Two equal pulls differ by 30 % | 4 rounds | 5 | 6 |
|---|---|---|---|
| Machine, truth 1.7 kg (our guess): possible / too close / none | 79 / 21 / 0 | 80 / 20 / 0 | 80 / 20 / 0 |
| Machine, truth 3.0 kg | 0 / 30 / 69 | 0 / 31 / 68 | 0 / 29 / 71 |
| Locked : free, wrong yes / yes is missed | 1.6 / 39 | 0.7 / 45 | 1.3 / 22 |
| Locked : turned, wrong yes / yes is missed | 1.9 / 3 | 0.9 / 3 | 1.7 / 0 |

- **The machine does not need more rounds.** The doubt sits in the helper's push, the same in every round.
- **So the rule is "four count" and no longer "five count",** as before only when the clock, rain or a broken part ended the morning. With four or five rounds all must be over 1. Six stay the goal, because the sixth halves the missed yes for free wheels.
- **Which pull decides nothing about the machine?** LOCKED and FREE. **Both have left the rounds (decided by the parent session, 24 December, before any pull).** A round is one TURNED pull, the sticks stay on all morning. LOCKED stays as the first and the last pull: the two show if the sand changed. (I had also written "under 2.1 kg the cart was hardly stuck". That rule is gone: `helper/patent` calculated that it throws away 10 to 15 of 100 good mornings and does not catch the bad ones. The ruler in the film does.) At the end, if they are still fresh, comes one pull with a plain wooden stick (`docs/report/WHAT_IS_EACH_TEST_WORTH.md` says it tells more than three free pulls). 8 pulls and the stick, not 18. **Lost:** a yes or no to "do free wheels help?", "how many times easier", and the outside part of the cart paper.
- **The pins stay in while you dig,** also for TURNED: without them the helper would have to hold the sticks all the time and could not dig.
- **Sticks at 11 and at 10.** Found by the helper who checked the cart: with the stick tied along the thick spoke and leaning back, the pins miss their holes, and LOCKED could break a thin spoke. Now the stick is tied to the two thin spokes, pins first.
- **A "no" with four rounds** for free wheels, on a day of its own: over 1 in 1 or fewer, not 2. Found by the owner of the sand papers: 2 of 4 would be a wrong no in 35 of 100 cases, not 7.
- **The cart paper keeps its own rule:** under five rounds no result outside.
- **Weak point:** the minutes are guesses of three readers, and at 40 % difference between equal pulls the wrong yes with four rounds is 3 of 100.

**Four seconds without eyes on the cord:** the film shows cart, cord and scale, and "a jerk or a crack: stop at once" stands in the step.

## Pages 11 and 12 as they were sent, played by three more readers

24 December 2026, on paper, kilos invented (truth of the invented day: middle T 1.2, push 0.8, together 2.0). Minutes and effects in kg are GUESSED by the readers. **All these words went onto the pages in the evening of the same day.** Only what changes the verdict or hurts:

| What | Who | Effect | Fewest words |
|---|---|---|---|
| **"Middle one = the two in the middle": of the row on paper, or by size?** In the row it was 1.3 + 0.8 = 2.1, "too close", not 2.0, "possible". The same on page 11: D 1.4, S 1.9, "again" | one had to guess, one took it right | 0.1 kg here, any size on another day | "Sort by size first." |
| **The scale is on lb in the morning.** Page 11 finds it, page 12 lets one circle "lb" and go on | could happen to all three | 1.2 reads 2.6, with the push 3.4: "none". Whoever types the 2 litres into the chat is saved, by hand nobody is | "4.4? Change to kg." |
| **The student pulls before the helper turns** | could happen | the scale keeps the peak, up to a locked pull | "Both start on one." |
| **The helper leans or pushes without noticing** | happened to the new helper, twice | 0.3 to 1 kg too low, towards a false "possible" | "Felt a push? Say so, again." |
| **A helper who was not at the practice** | all of the third play | the push on the page is another person's | "New helper: push 0.7 and guess", it stands only on page 11 |
| **Face over the sticks, hands at "Stop"** stand only on the adult's sheet | happened to the new helper | a stick in the face | "Helper: face away from the sticks. Stop: hands off." |
| Tape instead of pins: page 12 speaks only of pins | the toy truck | one wheel stays locked, T too high | "Tape: count four open." |

Two came to 2.0 kg, "possible", the third could not finish the sum without a push. Everything ended between 9:40 and 9:45. Fine: the push table, the stop numbers, lb on page 11, the time.

## One trench, page 12 written new: three more readers

24 December 2026, on paper, the same invented kilos. One student, one hurried student, one helper who was not at the practice. All minutes and effects GUESSED. Both students came to 2.0 kg, "possible", and both wrote "12 cm of dry sand over damp sand". The scale on lb, sorting, both on "one", eight pulls in one trench: clear to all.

| What | Happened? | What is different now |
|---|---|---|
| Dry top thrown onto the damp heap | to the hurried one | "Dry top aside first" |
| The trench took 40 minutes, not 20 | to both | "20 to 40 minutes" |
| Stirred only on top in three of eight pulls. Once the spade bit into the damp floor | to the hurried one | the words about stirring are bold, "down to its floor, not into it" |
| "Felt a push?" Turning always feels like pushing | doubt in six of six pulls | "You shoved the cart forward?" |
| "Face away" can mean: turn your back | could happen | "eyes on the sticks, head beside them, not above" |
| Scale goes dark while four pins come out. "Cord tight" stores a tug | could happen | pins out, cord slack, scale on, cord straight, near 0 |
| Cart not weighed | to the hurried one | "Weigh it. Too much? Pour water out" on page 11 |
| New helper: a dry run needs a smooth floor and a table leg, the beach has none | to the new helper | practise three times, push 0.7 and "guess". The dry run at home afterwards |
| "To the front": how far? | to the new helper | "to 2 o'clock" |

**Clock with the trench** (CALCULATED from guesses, four_rounds.py, first round later by the trench). Of 100 mornings six rounds are done in 100 with 20 minutes, 99 with 40. Helper one hour late as well: six in 73 or 27, four in 97 or 84.

These last words were not played again.

## The ruler cut on page 12: two last readers

24 December 2026, on paper, invented kilos. A student on a beach with 6 cm of dry sand, and a helper. **Nothing dangerous found.** Verdicts right: 3.25 kg "none", and 2.05 kg "possible". The trench took 43 and 50 minutes in their play (GUESSED), all six rounds were done before 10 o'clock.

| What | Happened? | What is different now |
|---|---|---|
| Sand was swapped after a step: cut again? Does "none" still count? | to both | "cut again", and "if every cut ran flat at last". A mended cut that then ran flat counts |
| No box for the cut on the form | could happen | "Every cut flat? yes / no". The program and the phone form ask too: without a yes, over 2.9 kg is "too close to call" |
| Gloves stood only on the adult's sheet, the cut only on page 12 | both | on both now |
| The push could be added twice, on page 12 and in the sum boxes | could happen | the boxes take the kilos of the scale, the push comes once, at the middle one |
| Stick hammered without soft wood | could happen | on page 12 |

**Left as it is:** "dry sand 20 to 40 minutes" (both needed a little more), the scale back on lb in the middle of the morning, a last locked pull much heavier than the first.

These words were not played again.
