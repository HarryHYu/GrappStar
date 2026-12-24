# The first evening with the plastic dart, rehearsed on paper

24 December 2026. Played from `KEDGE_v37_after_the_print.pdf`, `KEDGE_v37_build_in_pictures.pdf` and part 4.0 A of `ELECTRONICS_BUILD.md`, on the real shapes (`kedge/out37`). **Nobody has built it in this order. All minutes are guesses.** The page to take along: [DART_ONE_EVENING.pdf](DART_ONE_EVENING.pdf).

## What would go wrong, worst first

| | Find | What happens | On the page |
|---|---|---|---|
| 1 | Nobody has measured a brass insert yet. The holes are for 4 mm, the packet says "M3 x 4 x 5", which can also mean 5 mm wide | the evening stops at step 0, or the body splits | ruler first, tape instead of brass if it is 5 mm |
| 2 | The sheet screws both hinge caps on in step 15 and takes both off again in step 20 | twice the work with the smallest parts, and an arm can fall off with the cap | another order: covers first, then the leg, then each side once. Every way checked on the shapes: free (`paths.txt`) |
| 3 | The corner test comes after the caps, with the trays in | file dust in the dart, or the test is skipped | test and file before trays and covers, the arm only held on its shaft |
| 4 | Support sits 38 mm deep in a hole of 15 x 19 mm and 27 mm deep in each drill | no finger gets there. "It stops" then looks like a bad fit | orange places in picture 1, pliers and tweezers on the list |
| 5 | "Left" means left for the person the nose points at. A person who sits in the dart would say right | drills and arms swapped: the threads turn the wrong way | said in bold, L and R written on first |
| 6 | No motors, so nothing stops the round shafts | they slide in or fall out when the body is turned over | two card rolls, shafts only after the last turning over |
| 7 | Part 4.0 A: the motor stands loose, one finger holds it, two clips, a battery for one second, and eyes on the shaft | needs three hands, and the leg motor's shaft has been cut by then, which cannot be undone | not tonight |

**Look alike:** both trays (101 and 99 mm long), both covers, both drills, both arms, both caps. **The same and may be swapped:** the two round shafts, the six-sided pieces.

**Falls out when turned over:** card roll 2 and the round shafts (until the lid is on, the shafts until the caps are on), the leg (until step 11).

**How tight?** Each part was moved 0.2 mm to the side, as a bad print would do. Free: holder, round shafts, leg (nearly). Touching: arm on its shaft, six-sided piece in the leg, edges of trays and covers, feet of the caps.

Files: `paths.py` moves the parts, `pictures.py` draws, `make_page.py` makes the page.

## The second evening

[SECOND_EVENING.pdf](SECOND_EVENING.pdf): ten tries of about a minute each on the finished plastic dart, before the black one is printed. Page: `second_page.py`, numbers: `second.py`, `second.txt`.

- **Why few sizes and many questions.** The dart's own program turns five sizes into gaps and reacts to 0.03 mm. A ruler reads to about 0.3. So a ruler number would change the drawing for nothing. "By thumb, filed, falls out" decides better. The five sizes stand at the bottom for a caliper.
- **Calculated from the drawing:** points of the drills 46 mm below the table top (43 mm at 47 degrees, 49 at 52), the point can be pushed about 4 mm to and fro sideways, 117 g of plastic when full, about 125 with screws, brass, clips and card.
- **My judgement, for the dart's owner to confirm:** the limits 8 mm, 43 to 49 mm, 110 g, and 2 kg at the paperclip (half of the 4 kg that plain plastic may take).
