"""One page: what we expect before the hand test. All numbers come out of ../turning/expect.json. Run: python make_expect.py -> EXPECT.md, EXPECT.pdf
After the test has begun do not run it again: the page must stay as it was signed."""
import json, os, sys, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); F = os.path.join(H, "../turning/expect.json"); J = json.load(open(F)); code = hashlib.sha256(open(F, "rb").read()).hexdigest()[:10]
SO = (("Ordinary garden ground, not dug", "settled loam"), ("Lawn, or dry and hard", "firm lawn"), ("Bed, dug that day", "dug bed"), ("Damp sand", "damp sand"), ("Dry sand", "dry sand"))
d = lambda g, w, load="150|45": J[f"hand|{g}|{w}|{load}"]
mm = lambda x: "61" if x > 60 else f"{x:.0f}"
cell = lambda v, i: mm(v["q"][1][i]) + (f" ({mm(v['q'][0][i])} to {mm(v['q'][2][i])})" if mm(v["q"][0][i]) != mm(v["q"][2][i]) else "")
A = "\n".join(f"| {'**'+n+'**' if w == 'first' else ''} | {'A' if w == 'first' else 'B'} | " + " | ".join(cell(d(g, w), i) for i in range(4)) + f" | {d(g, w)['past20'][2]:.0f} |" for n, g in SO for w in ("first", "second"))
B = "\n".join(f"| {n} | " + " | ".join(cell(d(g, w, l), 2) for l in ("300|45", "1000|45") for w in ("first", "second")) + " |" for n, g in SO[:3])
lim = lambda g, l, i: (min if i == 0 else max)(d(g, w, l)["q"][i][2] for w in ("first", "second"))      # 0: under this is outside the 8 of 10 of BOTH sums; 2: over this
rows = [("Ordinary ground", "settled loam", "150|45", "150 g"), ("Ordinary, WRONG way", "settled loam", "150|45|wrong", "150 g"), ("Ordinary ground", "settled loam", "300|45", "300 g"), ("Ordinary ground", "settled loam", "1000|45", "1 kg"),
        ("Bed, just dug", "dug bed", "150|45", "150 g"), ("Bed, just dug", "dug bed", "300|45", "300 g"), ("Bed, just dug", "dug bed", "1000|45", "1 kg"), ("Lawn, hard ground", "firm lawn", "150|45", "150 g"), ("Lawn, hard ground", "firm lawn", "1000|45", "1 kg"),
        ("Damp sand", "damp sand", "150|45", "150 g"), ("Dry sand", "dry sand", "150|45", "150 g")]
W = "\n".join(f"| {n} | {p} | {'**under ' + str(int(lim(g, l, 0))) + '**'} | {int(lim(g, l, 0))} to {'61' if lim(g, l, 2) >= 60.5 else int(lim(g, l, 2) + .5)} | {'it cannot be' if lim(g, l, 2) >= 60.5 else '**over ' + str(int(lim(g, l, 2) + .5)) + '**'} | | |" for n, g, l, p in rows)
wr = lambda g, w: cell(d(g, w, '150|45|wrong'), 2) + ' mm'
b = lambda w: d("settled loam", w)["q"]
md = f"""# What we expect in your garden before you try

**Written on 24 December 2026, before any drill of ours was in soil.** Read it, sign it, then dig. After that nobody changes a number here. Code of the numbers: {code}.

**The test:** one drill by hand, leaning 45 degrees, always the same push (`BITE_TEST.pdf`; 90 turns only in its last row). Go on to 40 turns. Take the **middle of your 3 tries**. **How to read it:** depth along the drill in mm. First the middle, then the range for 8 of 10 gardens. **61 = all the way in.** A and B are our two sums. They disagree, and we show both.

## Push 150 g, like the dart with a gentle pull on the rope

| Ground | Sum | 10 turns | 20 turns | 40 turns | 90 turns | Past 2 cm after 40 turns, of 100 gardens |
|---|---|---|---|---|---|---|
{A}

## More push, after 40 turns

| Ground | 300 g, A | 300 g, B | 1 kg, A | 1 kg, B |
|---|---|---|---|---|
{B}

## What proves us wrong: your number beside ours

Write your **middle of 3** after 40 turns, in mm, only for the lines you did. Then tick the word: **too high** (we promised more than your ground gave), **right** (inside what 8 of 10 gardens should give), **too low**. One line can be bad luck: 1 garden in 10 is harder than our range. **Two lines or more outside: our sums are wrong, and we write that down.**

| Ground | Push | Our sum too HIGH | Right | Too LOW | You, mm | So it was |
|---|---|---|---|---|---|---|
{W}

- **Ordinary ground at 150 g cannot prove us both wrong.** The range goes from {b('first')[0][2]:.0f} mm to all the way in. That is how little we know. But it can choose: **under {b('second')[0][2]:.0f} mm speaks against B.** The hole after **10 turns** chooses better than after 40: **15 mm or more speaks against A, under 10 mm against B.** Going in all the way does not refute A, it only makes A unlikely.
- **Turned the wrong way, 150 g, 40 turns:** ordinary ground {wr('settled loam','first')} (A), {wr('settled loam','second')} (B). A yes there: about 0 in 100. Of 100 ordinary gardens with a yes the right way, {J['hand|settled loam|first|150|45|wrong']['deeper']} and {J['hand|settled loam|second|150|45|wrong']['deeper']} go at least 1 cm deeper than the wrong way. **If the wrong way goes as deep, the test says nothing about the thread.**
- **One garden is one soil.** So expect nearly all tries yes, or nearly all no. Half and half would surprise us.

**The one guess behind all of this:** nobody knows how hard the first 5 cm of your garden are (we took half as hard at the top). A crust, or as hard at the top as below: a "too high" is then no surprise. Soft, loose top: a "too low" is none. The push test (a stick and a kitchen scale) finds out: curve ________. Also guessed: how much turning helps, how well a hand keeps its push. The real dart lies flatter and can slide: it will do worse than your hand.

Ground: ________________ Days since rain: ____ Read before the first try, date and time: ________________ Initials: ______ / ______
"""
open(H + "/EXPECT.md", "w").write(md); import sheet; sheet.CSS += "@page{margin:9mm 13mm}body{font-size:9pt;line-height:1.2}h1{font-size:16pt}h2{font-size:11pt;margin:5pt 0 1pt}table{font-size:8.6pt;margin:3pt 0}td{height:9.5pt}td,th{padding:.7pt 4pt}p,li{margin:2pt 0}"; sheet.pdf("expect/EXPECT")
