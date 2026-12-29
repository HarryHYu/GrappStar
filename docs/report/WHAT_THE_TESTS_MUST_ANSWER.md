# What the tests must answer

24 December 2026. Three fresh readers got the long report and nothing else: one with the eyes of a soil engineer, one of a robot engineer, one of a statistician. **They were language programs, no people.** They wrote 29 objections. All three said the same: **major revision, not rejected.** Honest, but some numbers did not fit together, and the first test asked too little.

## Only a test can answer these

Our guesses are calculated. Nothing has been tested.

| Question | Test that answers it | What we say before |
|---|---|---|
| Do the drills get in with the push that the dart really has? | One drill by hand (`BITE_TEST`): first 150 g, on the second day **ten flat tries with 50 g**. At the start the dart has only 26 g, or about 50 with its leg out in front | In settled, moist garden soil the black dart gets past 2 cm somewhere between hardly ever and nearly always by our sums; it depends on how hard the first 5 cm are. (With the surface half as hard as 5 cm down, as we guessed before, it is roughly 10 to 30 of 100 places by three sums, in lawns in 4 to 11, in dry ground hardly ever.) All the way in stays rare there, 0 to about 16 of 100. A blunt stick and a kitchen scale show which in five minutes: testkit/push_test. Nothing is tested. (Leg out. As the program is today: 2 to 8.) The ten with 50 g: rather no |
| How hard does the dart hold at the depth it reaches? | Pull test T2, with the depth written down at every pull | 2 or 10 N in settled soil, by two sums. 38 N only all the way in |
| How sticky is the soil, and does drilling make it weaker? | Block pull (`is_it_normal/BLOCK_PULL.pdf`), beside the garden pulls. For the drilling part: the thick stick in a screw hole, garden rounds 11 and 12 | 3 to 8 kPa in settled soil. Half of it left after drilling (a guess) |
| Do our sums for sticks and screws fit a real garden? | Garden pulls, 12 rounds on two mornings | thick stick 6.1 kg (1.5 to 11) |
| How much do pulls scatter in one garden? | The same garden pulls | 30 %, a guess. It decides how many pulls the later tests need |
| What does a stuck rover need when its wheels turn? | Sand morning 1, wheels **turned by the helper**. Free wheels alone do not answer it | 1.7 kg for a cart of 5 kg |
| Why do dug-in wheels need more than one measured wheel did? | Sand morning 1, wheels locked | 4.3 kg (2.5 to 11.5). Our sum says: they push a wall of sand |
| Does so light a scoop dig in, and how hard does it hold? | Ten drops of the small one, then sand morning 2 | 6 of 10 bites. 5.5 kg for the 140 g scoop |
| Do ribs help our cart? | Sand morning 2, five pairs | farther in 5 of 5 |
| Does the dart get upright on a real slope? | T3, board and doormat, dart on its side | 10 of 10, in a simulation in which the drills bite easily |
| How hard can the winch really pull? | T6, winch against a luggage scale, **on a dummy post, before any tow** | the program stops at 50 N. Without it, by our guess of the motor, about 170 N, or less if the filament fuse breaks first (149 N with a full drum, 201 with an empty one) |
| Does the hold fall when the rover comes near and the line gets steep? | T2, five more pulls with the line 28 degrees up | only 6 % less, by our sum |
| Does a turned in screw differ from a tapped in peg because of the thread, or because of the way in? | Not in the plan: it would need pegs turned into a hole | we cannot say |
| How much does one strip of garden differ from the next for the same pin? | The strips of the screw and peg test | 5 to 25 %, a guess |
| What is lost at the thread guide of the table cart? | Pull a known weight over the guide | a factor 1.3, a guess |
| Does pulling the pins out of a sunk cart disturb the sand? | Not in the plan: a free cart sunk without pins beside one with | not checked |
| Do the results hold in a second soil, or at another depth? | A second garden, longer pins | not tested, one of each |
| What do the launcher and the dart really weigh? | Kitchen scale | about 6 kg and 258 g, from the drawings |

**What these tests cannot say:** anything about 100 soils. One garden speaks for one garden, one beach for one beach.

## What was wrong or unclear, and is repaired in the report

| Said by | Objection | Now |
|---|---|---|
| all three | A yes at 150 g does not show that the dart is worth finishing | said: a no counts, a yes is only a first step |
| all three | 38 N stood in front, although the drills hardly ever get that deep | 2 or 10 N comes first. The sentence "about half of all gardens" was wrong without "pressed in all the way" |
| two | "0 and 1 of 100" and "1 and 8 of 100" for the same depth | the second pair was an older way of counting. Out |
| robot | "The winch stalls at 75 N" does not fit our own formula | **right, that was wrong.** 75 N is what the winch parts are drawn for |
| all three | The stop mark for the wheels did not fit the weight of the rover | half of the weight for 2 and 3 kg, 0.31 for 5 kg. The reserve is named |
| two | "Cannot free a small rover" is too firm | "probably", with the limit 0.25 |
| two | More pull needed than the measured wheel, no reason given | reason given, and that it is calculated |
| two | "Turns upright" is judged in soil that lets the drills in; 580 landings do not fit the figure | both said |
| two | "Worth building" was never explained, no range | explained; "none" lies between 40 and 74 if one guess changes |
| robot | Our answer "fits only loose sand", but there it holds least | corrected |
| soil | Stickiness decides the dart's hold too; two wedges overlap; values missing | said, with three numbers. The sum already counted a shared wedge |
| soil | "Our guesses fit" is too kind | only the test sticks in dry sand |
| statistics | Two end points in one comparison; "fix the number of tries" against "eight more rounds" | both readings for both anchors; the rule for more is fixed before |
| statistics | No error rates for the small rules | said for the screw and the garden pulls |
| two | Sources of others' numbers are hard to find | the four files that hold them are named, the tent stake has its link |

**Checked, and not a mistake:** the steep line was in our sum (6 degrees). The garden rule already uses 97 % for its two looks, so luck alone fools it in at most 5 of 100, not 8. The older reader's report is in `docs/review/peer_review`.

## Two things decided afterwards

1. **The first drill visit stays at 150 g:** a no there saves everything else. Behind a yes the second visit now asks for the start: ten flat tries with 50 g (`BITE_TEST`, last page).
2. **The run sheet of the dart gives "the winch stalls at about 75 N" as the reason for the rope test of 80 N.** The test itself is still sensible, the post is not made for more. But the reason is wrong: only the program keeps the pull low. *Repaired in the run sheet on 24 December.*
