# Read as a stranger: which sentences to change

24 December 2026. A judge or a professor reads the first page, the summary and the ending. There both reports still tell the older story: "we built an anchor". The newest answer, "most likely build none", comes late or not at all. **These are proposals. The reports themselves are not changed here.**

**The words to remember:** *We wanted to build an anchor that frees a robot. Our own sums now say: good wheels, stop early, build no anchor.*

**Checked in a trial copy:** every old text below stands exactly once in its file. With all changes together the short report keeps its 4 pages, the long one has 17 instead of 16, the number checks of both reports pass, and so do the tests of the papers. **Put all changes of the short report in together:** with only some of them it can grow to 5 pages.

**For the student to decide:** the title of the long report still promises "a thrown anchor that screws itself into the ground". A possible line below it: *and why we would not build it today*.

## The short report: `docs/report/short/SHORT_REPORT.md`

### 1. Page 1, first paragraphs

The question is asked and not answered for three pages. A judge who reads only page 1 thinks that we recommend the anchor.

Old:

```
**can a small robot carry its own anchor, throw it, and pull itself out?**
```

New:

```
**can a small robot carry its own anchor, throw it, and pull itself out?** Our best answer today: **probably not. Today we would build no machine at all.** Good wheels, stopping early and a person with a rope come first. We have not tested this yet. Here is how a project about an anchor came to argue against its own idea.
```

### 2. Page 1, last line before the student's box

It promises a story but not its direction.

Old:

```
On paper it looked like one. Then we began to check.
```

New:

```
On paper it looked like one. Then we began to check, and our own sums took it apart, piece by piece.
```

### 3. What others have measured, last paragraph: take it out here

It moves to page 2, where there is room. Else the report grows to five pages.

Old:

```
Who gets stuck at all? We read 25 public reports. Only 3 of those robots were in loose soil. Most hung on pipes, rails and rubble, or sat in mud. Our anchor would have helped none of the 25.
```

New: nothing, take it out.

### 4. Before the heading What others have measured: put it in here

The same words, now with a heading of their own.

Old:

```
## What others have measured
```

New:

```
## Who gets stuck at all?

We read 25 public reports. Only 3 of those robots were in loose soil. Most hung on pipes, rails and rubble, or sat in mud. Our anchor would have helped none of the 25.

## What others have measured
```

### 5. So what gets it out? (list)

The strongest and simplest point, the wheels, is missing. The other points move down by one.

Old:

```
1. **Stop early.** A robot
```

New:

```
1. **Good wheels.** By our sums 3 kilograms on ribbed wheels, 15 centimetres high and 5 wide, need help in at most about 1 of 100 crossings of dry sand, on our narrow, smooth cart wheels in about half.
2. **Stop early.** A robot
```

### 6. same list

only the number

Old:

```
2. **A person,** wherever
```

New:

```
3. **A person,** wherever
```

### 7. same list

only the number

Old:

```
3. **Slowly turning wheels and a light pull together.**
```

New:

```
4. **Slowly turning wheels and a light pull together.**
```

### 8. same list

only the number

Old:

```
4. **A small screw, set before the crossing.**
```

New:

```
5. **A small screw, set before the crossing.**
```

### 9. same list

only the number

Old:

```
5. **Not our present machine.**
```

New:

```
6. **Not our present machine.**
```

### 10. The paragraph after the list

This is the answer of the whole project. It must stand out, say what "100 places" are, and say how weak the 32 is.

Old:

```
We put all our guesses for a robot of 3 kilograms into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is the scoop, in 10 the screw. For heavier robots it looks worse. That is not the answer we hoped for. But we found it before the launcher was built.
```

New:

```
**So the likeliest answer is: build none of them.** We put all our guesses for a robot of 3 kilograms into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is the scoop, in 10 the screw. Guesses, not measured chances: if the scoop holds 30 percent less than we think, only about 17 of its 32 are left. For heavier robots it looks worse.
```

### 11. list, the small screw

One sentence less, so that the report stays at four pages.

Old:

```
 For one day this was our favourite. But by newer sums
```

New:

```
 By our newest sums
```

### 12. The end, after the table and before the student's last box

The report stops at a table. The last thing a reader sees should be the answer.

Old:

```
@@STUDENT What did the tests show,
```

New:

```
**If you remember one thing:** we wanted to build an anchor that frees a robot. Our own sums now say: good wheels, stop early, build no anchor. January shows if that is true.

@@STUDENT What did the tests show,
```

## The long report: `docs/report/GrappStar_Report.md`

### 13. Summary, first paragraph

The summary never says 58, 32, 10. It stands only in section 8.

Old:

```
**What we wanted.** A small rover that is stuck
```

New:

```
**The answer today: most likely, build none of our machines.** For a rover of 3 kg we put all our guesses into one sum. In 58 of 100 imagined places no machine of ours is worth building, in 32 it is a scoop laid out by hand (corrected on 24 December: not thrown), and in 10 a small screw that is set before the crossing. The thrown dart is not among them. These are guesses, not measured chances. Good wheels help more than any of the machines (section 8).

**What we wanted.** A small rover that is stuck
```

### 14. Summary, table

38 N is only true where the drills go in all the way. Most readers will take 38 N home.

Old:

```
| about 38 N, 20 to 60 N is likely, only if the drills get in | the weight of 4 kg, no more |
```

New:

```
| about 38 N, 20 to 60 N is likely, but only if the drills get in all the way | at the depth they really reach only 2 or 10 N, by two sums [S52] |
```

### 15. Summary, last paragraph

It names two tests. Today there are more, and the small screw is the cheapest one that can change the answer.

Old:

```
**What comes first.** Not more design. One drill turned into the garden by hand, 20 minutes. Then a small stuck cart, pulled out with locked and with free wheels, first in salt on the kitchen table. These two tests decide which anchor, and if any launcher, is worth building.
```

New:

```
**What comes first.** Not more design. One drill of the dart turned into the garden by hand, 20 minutes. The small screw the same way, and pulled, one hour. Then a stuck cart of 5 kg in dry sand on two mornings, with locked wheels and wheels turned by hand, and the scoop beside it. These tests decide which machine is worth building, or that none is. More than 200 guesses for them were written down before the first test.
```

### 16. Section 8, after the 58, 32, 10

The report never says that wheels may make the anchor needless.

Old:

```
A person with a rope is better wherever a person can stand. That speaks against
```

New:

```
A person with a rope is better wherever a person can stand. And good wheels may make the anchor needless in sand: by a sum that fits 18 measurements by others, a rover of 3 kg on ribbed wheels 15 cm high and 5 cm wide would need help in at most about 1 of 100 crossings, on the narrow smooth wheels of our cart in about half of them (42 to 84) [S53]. All this speaks against
```

### 17. Section 11, first line

A judge will ask how we stop ourselves from bending the result.

Old:

```
Our sums have done what they can. The order now, cheapest first:
```

New:

```
Our sums have done what they can. More than 200 guesses for these tests are written down with a date, and a program will compare them with what we measure [S54]. The order now, cheapest first:
```

### 18. Section 11, table, new line below test 1

The cheapest test that can change the answer is missing.

Old:

```
| **2** | **The wheel test** [S47].
```

New:

```
| **1b** | **The small screw, turned in by hand**, pressed with 0.9 kg like a rover of 3 kg can, then pulled where it stopped | one hour | if the screw stays in the race: it must hold 2.5 kg in 2 of the first 3 tries, then in 8 of 10 more |
| **2** | **The wheel test** [S47].
```

### 19. Section 11, below the table

No longer true: the sheet for the sand has turned wheels since 23 December.

Old:

```
Test 2 has free wheels, not driven ones. Slowly driven wheels should need less than free ones, so it measures the careful side of the number.
```

New:

```
On the kitchen table the wheels are locked or free, not driven. In the sand a helper also turns them, because a real rover drives its wheels while the winch pulls.
```

### 20. Appendix D

The number S51 is used twice. The hold sum gets S52, two sources are new.

Old:

```
| S51 | `docs/next_version/drill_bite/hold_there/HOLD_THERE.md` | the hold at the depth really reached, beside a peg, the small screw and the scoop |
```

New:

```
| S52 | `docs/next_version/drill_bite/hold_there/HOLD_THERE.md` | the hold at the depth really reached, beside a peg, the small screw and the scoop |
| S53 | `jetson_smart/WHICH_WHEEL.md` | which wheel needs help in sand, by a sum |
| S54 | `docs/report/predictions/README.md` | all guesses before the first test, and the program that judges them |
```

### 21. Section 7.3 or 7.4, line with 14 and 42 of 100

It points to the same double number.

Old:

```
14 and 42 of 100 [S51]
```

New:

```
14 and 42 of 100 [S52]
```

### 22. End of section 14, before the student's gap

The long report has no last word.

Old:

```
**[GAP: in the student's own words. Which ideas were mine?
```

New:

```
**What stays, whatever the tests say.** This project began with a thrown anchor and has come to argue against it. That was found with sums, before the launcher was built. The tests now have to show if the sums are right.

**[GAP: in the student's own words. Which ideas were mine?
```
