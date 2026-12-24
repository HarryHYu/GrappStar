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
lim = lambda g, l, i=2: int(min(d(g, w, l)["q"][0][i] for w in ("first", "second")))      # under this: outside the 8 of 10 of BOTH sums
rows = [("Dry sand", "dry sand", "150|45", "150 g"), ("Damp sand", "damp sand", "150|45", "150 g"), ("Bed", "dug bed", "300|45", "300 g"), ("Bed", "dug bed", "1000|45", "1 kg"), ("Ordinary ground", "settled loam", "1000|45", "1 kg"), ("Lawn, hard ground", "firm lawn", "1000|45", "1 kg")]
W = "\n".join(f"| {n} | {p} | **{lim(g, l)} mm** | |" for n, g, l, p in rows)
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

## What proves us wrong

Under this depth after 40 turns, **both** sums are wrong there. One line can be bad luck: 1 garden in 10 is harder than our range. **Two lines or more: our sums are wrong, and we write that down.**

| Ground | Push | Both wrong if under | You measured, mm |
|---|---|---|---|
{W}

- **Ordinary ground at 150 g cannot prove us both wrong.** The range goes from {b('first')[0][2]:.0f} mm to all the way in. That is how little we know. But it can choose: **under {b('second')[0][2]:.0f} mm speaks against B.** The hole after **10 turns** chooses better than after 40: **15 mm or more speaks against A, under 10 mm against B.** Going in all the way does not refute A, it only makes A unlikely.
- **Turned the wrong way, 150 g, 40 turns:** ordinary ground {wr('settled loam','first')} (A), {wr('settled loam','second')} (B). A yes there: about 0 in 100. Of 100 ordinary gardens with a yes the right way, {J['hand|settled loam|first|150|45|wrong']['deeper']} and {J['hand|settled loam|second|150|45|wrong']['deeper']} go at least 1 cm deeper than the wrong way. **If the wrong way goes as deep, the test says nothing about the thread.**
- **From 40 to 90 turns** we expect 5 mm or more only in {d('settled loam','first')['more5']:.0f} (A) to {d('settled loam','second')['more5']:.0f} (B) of 100 ordinary gardens. Most others stand still by then, or are all the way in.
- **One garden is one soil.** So expect nearly all tries yes, or nearly all no. Half and half would surprise us.

**Guessed in here:** how hard the top 2 cm are, how much turning helps in loam, how well a hand keeps its push. The real dart lies flatter, pulls with two drills, and can slide away. It will do worse than your hand.

Ground: ________________ Days since rain: ____ Read before the first try, date and time: ________________ Initials: ______ / ______
"""
open(H + "/EXPECT.md", "w").write(md); import sheet; sheet.CSS = sheet.CSS.replace("font:9.9pt/1.29","font:9.3pt/1.24").replace("height:16pt","height:11pt").replace("padding:2.6pt 5pt","padding:1.6pt 5pt").replace("margin:12mm 15mm","margin:10mm 14mm"); sheet.pdf("expect/EXPECT")
