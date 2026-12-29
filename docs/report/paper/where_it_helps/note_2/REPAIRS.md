# Repairs for the "pull low" paper

29 December 2026, 06:00 UTC. For the helper who writes the paper. This page stands alone.

**Which paper.** The four readers read the first version (`where_it_helps/note/paper.pdf`). By now there is a second one (`where_it_helps/note_2/paper.pdf`, "First lower the line, then strengthen the anchor") that already mends several of their points. **All pages and sentences below are those of the second version.** Repair 4 is about the first.

**Everything here is calculated from guesses. Nothing was measured by us.** Three numbers in a row are always sets 1 / 2 / 3. New numbers: `repair_numbers.py` and `repair_numbers.txt` beside this page (5 seconds, uses your own `core.py`, writes nothing into the repository).

## First: does anything turn the main result round?

**Yes, for weak anchors. None of the four readers saw it; it came out while I checked them.** "First the line, then the anchor" is true for the 55 N anchor of the paper. For an anchor that holds about 10 N or less it is the other way round.

| Anchor holds, sits in 60 of 100 | Twice the strength, line stays at 55 cm: more saved | Line from 55 down to 8 cm: more saved | First |
|---|---|---|---|
| 6 N (our own dart in dry sand, by our sums) | **3.9 / 2.1 / 1.9** | 0.1 / 0.2 / 0.2 | strength |
| 10 N | **3.1 / 2.0 / 1.7** | 0.6 / 0.8 / 0.9 | strength |
| 15 N | 1.7 / 1.3 / 1.2 | 1.7 / 2.3 / 2.4 | about equal, line a little ahead |
| 20 N | 1.0 / 0.8 / 0.8 | **3.1 / 4.0 / 4.3** | line |
| 55 N | 0.0 / 0.0 / 0.0 | **11.2 / 13.8 / 14.9** | line |

**How sure?** *Inside the calculation: very sure.* A second program (`again.py`, written from the text by one of the readers) gives the same picture in every row I ran (6 to 27.5 N), and so does the other tipping rule (over the axle). Both use the paper's rules, so they share its faults. *Where the border lies: only roughly,* between 10 and 20 N. *In real sand: unknown.* The reason is plain: a weak anchor slips long before the rover tips.

**A second thing could turn it round: a nose that carries.** If the sand holds the front of the body up, the gain of a low line goes away. The second version says so already ("Nose", page 4). Nothing more to do, except in repair 15.

The rest of the main result stands. With a 55 N anchor the low line won in every change that the readers and I tried.

---

## The fifteen repairs, heaviest first

### 1. Say for which anchor the main result is true

**Page 1, second line of the title.** Now: "A calculation from guesses". New:
> A calculation from guesses, for an anchor that holds 20 N or more

**Page 1, abstract, whole.** New (151 words, as long as the old one):
> A small rover that digs itself into dry sand can pull itself out with anchor, line and winch. We followed 40,000 imagined rovers of 5 to 10 kg through a rescue: alarm, driving back, one thrown anchor. The needed pull came from our guesses, a grain simulation, and a published drag curve. If the line leaves the rover 55 cm up, as on the launcher we drew, more than half of the rovers would tip, and twice the strength of a 55 N anchor saves almost nobody more. At 18 cm it helps, at least as much as lowering the line to 8 cm. A weak anchor turns this round: at 10 N or less, strength comes first. Our own dart holds about 6 N, by our sums. The wheels must not stand still. This is for a short nose, and all three calculations share one tipping rule. Nothing is tested.

**Page 2, section 5, after "It is what makes strength useful."** Add:
> **A weak anchor turns this round.** At 10 N, twice the strength at 55 cm saves 3.1, 2.0 and 1.7 more, a line at 8 cm only 0.6, 0.8 and 0.9. At 20 N it is 1.0, 0.8 and 0.8 against 3.1, 4.0 and 4.3. Our own dart holds about 6 N in dry sand, by our sums.

**Page 4, conclusion, first three sentences** ("In our calculation a stronger anchor is wasted ... helps even more."). New:
> In our calculation strength is mostly wasted on an anchor of 20 N or more while the line leaves the rover high. So for a rover with a short nose the line comes first: a quarter to a third of the wheelbase above the ground, with wheels that turn. After that, a stronger anchor helps, and one that sits more often helps even more. An anchor of 10 N or less must first get stronger.

**Why:** see the table above. Without this, the paper tells its own project to work on the wrong part first. The same limit belongs in every other text that says "the line's height beats the anchor's strength" (for example `target/TARGET_NOW.md`).

### 2. Tell the reader about the one real machine that speaks against us

**Page 3, section 7, new point 6 of the list** (it becomes point 5 if cut C is made):
> 6. **A check we had left out.** One real rover climbed 15° alone and 17° with its anchor [1]. With that anchor's 75 N, an early part of our sum promises 23° to 30°. The 75 N were measured in beach sand, the climb was on simulated Moon soil, so the check is not clean. But by our sum 3 to 13 N are enough for those 2 degrees. An anchor may hold far less in other ground.

**Why:** the project knows this (`checks.txt`; `RESULT.md` says "probably still too kind") and the paper is silent. I did the sum again: 30 / 27 / 23 degrees for 5 / 10 / 20 kg, and 3 / 6 / 13 N. The source gives the angles and says that the anchor failed. I found no mass of that rover in its text, so keep the range. It also shows that weak anchors (repair 1) are not a far-fetched case.

### 3. "43, 57 and 55 of 100 would tip over first" is counted wrongly

**Page 2, section 5.** Now: "The reason is tipping: at 55 cm 43, 57 and 55 of 100 rovers would tip over first, at 8 cm 3, 7 and 3." New:
> The reason is tipping: at 55 cm 61, 80 and 78 of 100 rovers need more than two thirds of the pull that tips them, and 54, 72 and 68 need more than all of it. At 8 cm it is 4, 10 and 4, and 1, 4 and 1.

**Why:** the program first takes out every rover whose line jams, whose blade breaks or whose throw is short, and only then counts the tippers. Those rovers would tip just the same. Your own `core.saved(...)` gives the right count as its second value: 60.8 / 80.4 / 77.7. "About half" in the old abstract becomes "more than half" (done in repair 1). It holds for tipping over the axle too: 52 / 69 / 65. This makes the paper stronger.

### 4. The first version is still the one that readers find

**File `docs/report/paper/README.md`, line 10,** links only to `where_it_helps/note/paper.pdf`. Link to `where_it_helps/note_2/paper.pdf` and add: "(second version; the first is kept in `note/`)".
**First version, page 1, line under the title,** and first line of `note/README.md`. Add:
> **Replaced by the second version (folder note_2).** The conclusion below, that a low line changes more than a stronger anchor, is true only when the line starts at 55 cm.

**File `note/REFEREE.md`, "The one sentence to keep ready".** Now: "a high line spoils every anchor". New: "a high line spoils every anchor of 20 N or more".

**Why:** at 18 cm twice the strength saves 21.1 / 19.4 / 20.5, the line at 8 cm 20.7 / 19.3 / 20.1. So the first version's conclusion is not what its own Figure 2 says. Do the first two edits before anybody gets a link.

### 5. Three hidden rules that a reader needs

**Page 2, just before Table 2, after "... are not quite the same."** Add:
> **Three more rules matter a lot.** With dead motors the wheels stand still; in to the axles their drag is about 1.3, 2.4 and 1.3 of the weight (5 kg). An alarm in time stops the wheels anywhere between 0.3 radii and the full depth. The needed pull is at least a tenth of the weight. The rest is in `system/RULES.md` and `INPUTS.md`.

**Page 4, "Where does it tip?", first sentence.** Now: "Our rule fits wheels that stand still." New:
> Our rule takes a point under the sand, 0.6 of the sinking deep; that fits wheels that stand still.

**Why:** a reader who worked from the text alone was off by 6.6 of 100 on average; with all missing rules told, by 0.7 (56 of 57 numbers within 2). The standing wheels alone cut the gap to 3.2. Good news you may add to section 7: "An AI reader filled the gaps in 150 other ways; with a 55 N anchor the line at 8 cm always beat 55 cm by more than 5 of 100."

### 6. Who did what: critics were AI runs, and the student's part is missing

**Page 3, section 7, "Use of AI".** Now: "The programs, the grain simulation, the criticism described below and the first draft of this text were made with AI tools under the direction of the student." New:
> An AI tool (Claude, by Anthropic) wrote the programs, the grain simulation, the criticism described below and the first draft of this text. The critics were runs of the same tool, not people. The student directed the work and [ONLY THE STUDENT CAN FILL THIS IN: what he decided, what he worked out by hand].

**Page 3, list.** "Then one helper did nothing but" becomes "Then one AI run did nothing but". "A critical reader saw" becomes "A second AI run saw" (or goes, cut C). "A critical reader found it" becomes "Another AI run found it". **Page 4, "Climbing":** "made by a critical reader and done again by us" becomes "made by an AI reader and done again by our program".

**Page 1, section 1.** Now: "We should have asked first: from where does the line pull?" New, **only if the student agrees**:
> The student said that the line must come down after the shot and stay very low. So we now ask: how much does it matter from where the line pulls?

**Why:** a teacher took "one helper" and "a critical reader" for people. The student's sentence is from 28 December; a first tipping sum of the project is from 23 December. So never write "before any sum" or "early on". Do not fill the bracket for him; if he gives nothing, end the sentence after "directed the work".

### 7. Name the old German patent first

**Page 1, section 2, start of "Anchors."** Add:
> Throwing an anchor and winching out is old: in a German patent filed in 1986 a vehicle fires an anchor on a rope and winches itself up a steep bank [9].

**Page 4, sources.** Add: "9. DE 36 17 566 A1, Verankerungsvorrichtung (anchoring device), Germany, filed 1986, patents.google.com/patent/DE3617566A1/en."

**Why:** the closest older work that the project knows is not in the paper. I opened it: launcher, rope, unit that stands the anchor up, unit that drives it in, winch on the front of the vehicle, bank too steep to drive out. If we name it, it speaks for us.

### 8. The alarm is too kind

**Page 1, section 2, "Warning."** Now: "we counted 18 cases in which it dug itself in; our alarm rule was in time in 13." New:
> we counted 18 cases in which it dug itself in. Our alarm rule was in time in 13, but we chose it after seeing them. In a stricter count of 12 events (8 on tracks) it called 1 s ahead or more in 5.

**Page 4, section 8, before "Where does it tip?"** Add:
> With the alarm in time in 40 and not 60 of 100, the order of the heights stays the same.

**Why:** our own pages say both things (`jetson_smart/stuck_alarm/README.md`: "kinder than a fresh test would be"; `alarm_study/paper.pdf`: 5 of 12). With 40 of 100, sits 60: 55 cm 8.7 / 4.6 / 4.4, 18 cm 18.6 / 15.1 / 16.1, 8 cm 21.1 / 18.0 / 19.2. The alarm study is being changed (shorter averaging does better): take its newest number on the day you print.

### 9. Figure 3 compares today's launcher unfairly

**Page 3, Figure 3.** Label of the first bar: "today's launcher, no alarm, no reversing". **Caption, add at the end:**
> With alarm and reversing, today's launcher gets 13 to 30, hardly more than those two alone. Light launcher: 47 N, line 3 cm above the deck.

**Page 3, text under it.** Now: "A person who lays the anchor is still the best." New:
> A person comes out best because we let that anchor sit in 85 of 100 tries, not 60.

**Why:** the bars below have alarm and reversing, the top one has neither. Checked: 0.8 / 0.3 / 0.3 without, 30.0 / 12.8 / 19.4 with; alarm and reversing alone 29.1 / 12.3 / 18.9. The 47 N and 3 cm stand in `system/chain.py`; a reader now thinks of 55 N and 18 cm.

### 10. "A third of the wheelbase": say it is a choice, and fix the grey band

**Page 1, section 3, last sentence.** New:
> We choose *x* = 1 and the balance point in the middle; then the line should leave no higher than **a third of the wheelbase**: about 10 cm for axles 30 cm apart. This is for turning wheels and a pull nearly straight ahead.

**Page 2, Figure 1.** In `figures.py`, `height()`: `axvspan(8.4, 12.6)` becomes `axvspan(10.0, 12.6)`.

**Why:** the third follows from 2/3 x 1/2 / *x*. At *x* = 0.68 it is about a half, at 1.3 a quarter. Standing wheels need 1.3 and more. For a pull to the side, half the track width takes the place of *a*, so the line must be lower still. The caption says 5 to 10 kg, but 8.4 cm belongs to a 3 kg rover; 5 kg gives 10.0.

### 11. "The wheels must turn slowly" was never compared with fast

**Page 2, section 6, after "and not 18, 17 and 17."** Add:
> We compared only these two: standing, and turning a little faster than the line pulls.

"Must turn slowly" is already gone from the new abstract and conclusion (repair 1). In Table 2 the words "turn slowly, a little faster than the line pulls" may stay: they say what was put in.

**Why:** no other speed was run, so "slowly" is an input and not a result.

### 12. Why pull forward?

**Page 4, section 8, before "Rocking, inching".** Add:
> **Which way?** Pulled back in its own track, with the anchor behind it, a rover comes out a little more often (28, 28 and 30, not 26, 24 and 25, line at 18 cm).

**Why:** a sharp reader asks it at once. One reader and I each did it with changes of our own and got the same numbers (28.1 / 28.1 / 30.3). At 8 cm 31 / 31 / 33 and not 29 / 27 / 28. It has no saved second program, and in sets 1 and 2 the drag on the way back is a guess (section 4 says so): keep the words "a little".

### 13. Two sources that help us

**Page 1, section 2, "High hitches", last sentence** ("For robots on a line on slopes, ... mounted higher [5]."; source 5 is already named in section 1). New:
> NASA's guide for pull tests puts the hitch low, at 29 % of the wheelbase, so that less load moves between the axles, and warns that the hitch sinks with the wheels [10].

**Page 4, "Climbing", after "A simple sum".** Add: "from measured rolling depths of a small wheel [11]".
**Sources.** Add: "10. C. Creager, V. Asnani, H. Oravec, A. Woodward, Drawbar Pull (DP) Procedures for Off-Road Vehicle Testing, NASA/TP-2017-219384, 2017, section 3.2.3." and "11. J. P. Hambleton, A. Drescher, Development of Improved Test Rolling Methods for Roadway Embankment Construction, report MN/RC 2008-08, 2008, table 5.5."

**Why:** I opened both. NASA's 29 % lies inside our "quarter to a third", and its warning is the mistake we made ourselves. NASA's reason is even load on the tyres, not tipping: do not claim more. `climb.py` says "we have not seen the report"; table 5.5 does hold its six depths and loads (2.0 mm at 3.8 N up to 13.8 mm at 15.1 N), so that note can go.

### 14. Figure 2 sounds as if we had this anchor

**Page 3, Figure 2.** Row "AS IT IS: line 18 cm, 55 N, sits 60" becomes "STARTING CASE: line 18 cm, 55 N, sits 60". **Caption.** Now: "Grey row: a thrown anchor as we imagine it today." New:
> Grey row: the thrown anchor we hope for. We do not have it.

**Page 2, section 5.** "the height of our launcher of today" becomes "the height of the launcher we have drawn".

**Why:** nothing "is" so today. The launcher exists as a drawing.

### 15. Say what result would prove us wrong

**Page 4, "Three measurements", points (2) and (3).** New:
> (2) the pull at which it tips, with the line at three heights, first on a table and then in sand; (3) how often the anchor sits, and what it holds, in 20 tries. If the sand holds the nose in (2), or the anchor holds under 10 N in (3), "the line first" is wrong for that rover.

**Why:** the table test cannot show the nose. In the test sheet write down two things: did the rear wheels lift, and did the rover go over. These two results are the ones that turn the paper round.

---

## Room: tried out, all fifteen fit on four pages

I put all new texts into a copy of the second version (`trial_paper.pdf`, `trial_paper.src.html` beside this page; the student's bracket is open, and labels and grey band in the figures are still the old ones). It needs these cuts:

- **A. Page 3, paragraph "From 67 to 43 and back to 46"** (94 words). New: "All corrections one by one: `note/why_lower.txt`."
- **B. Page 3, "In every version, before and after each correction ... the same idea of tipping."** Cut: it says itself that it proves nothing.
- **C. Page 3, list point 2 "A wrong headline".** Cut: it is about an older headline, and it stays in `REFEREE.md`. In "Probably a wrong guess" the last two sentences become "So set 3 was added."
- **D. Page 2, section 5:** cut the paragraph "For a light rover the height matters most ..." and the sentence "Below 18 cm, strength is worth more than going still lower."
- **E. Page 4, "A sloping line":** cut "If the line leaves behind the front axle, the slope also holds the rover down a little." and the row "The same, from half a wheelbase behind it" in Table 3. Its title begins "Other assumptions: saved by ...".
- **F. Page 1:** cut "This needs extra joints."
- **G. Form:** Figure 2 at 80 % width, sources 8.3 pt, page margins 12 / 15 / 12 mm.

**Would you rather keep the looks? Then leave out repairs 12, 13 and 11, in this order. Never 1 to 4.**

`build.py` stops at a number that stands in no file. Let `run.py` make the new numbers and add a dated note to `note_2/RULES.md`: "added after the first run: weak anchors, tipping count, pulling back".

## Already mended in the second version (do nothing)

The conclusion at 18 cm; "all three sets agree" (now: one shared tipping rule); the sloping line; tipping over the axle; climbing out of the hole; "it freed itself"; the sentence that the dart saves 5 or 6; "adds little mass"; the reason why a low line can be drawn too kindly. I did not find an error in the new numbers that I ran again: level line, twice the strength, axle. Your second program agrees within 1.2 of 100 on 137 values (`build.py`, run on a copy).

## Thrown out, and why

| Point of a reader | Why not |
|---|---|
| "A third of the wheelbase fails for 12 / 24 / 14 of 100" | True as a count (mine: 10 / 22 / 12 of all), but it costs almost nothing: at a third the anchor saves 29.3 / 27.3 / 28.3, at 8 cm 29.4 / 27.5 / 28.4. Most of those rovers are lost anyway. |
| "Source 1 argues for a high line" | Too strong. I read it: it says that the pull works against the load moving to the rear wheels on a slope. It never speaks of the height of the line. |
| "1.2 m and loose sand are not confirmed" | One reader could not open the manuscript. The project had read its text (`why_back/WHY_BACK.md`). |
| All eight missing rules as a table in the paper | No room. The three heaviest go in (repair 5), the rest stands in two files. |
| Set 4 and set 5 of the sand reader as new sets | More guesses on one tipping rule. The climbing row in Table 3 says the same. |
| Tipping over the axle with the push of the wheels added (16 / 11 / 11 and not 14 / 9 / 9) | More exact, but the order and every sentence stay. |
| "The student had said it early" | No dated proof. See repair 6. |
| A new title "Pull low before you pull hard" | The second version's title is as good; repair 1 adds the limit. |
| Marks (3 of 10, 52 of 100) | Opinions. They change no sentence. |

**One thing no wording can mend:** the paper has no measurement of its own. The table test with a toy car, forecast written down first, would add more than all fifteen repairs.

## What I checked, and what not

**Checked:** all numbers of repairs 1, 2, 3, 8, 9, 10 and 12 run again; the weak anchors also with the reader's program; sources 1, 2 and the three new ones opened at the place in question. **Not checked:** the grain simulation, the readings from figures, sources 4 to 8, and the sloping line with a program of my own.
