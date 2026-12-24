"""PULL_IT_THERE.md and .pdf, the back side of the drill sheet. Numbers from pull.json. Run: python make_sheet.py"""
import json, os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, ".."); sys.path.insert(0, D); J = json.load(open(H + "/pull.json"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def picture():
    f, a = plt.subplots(figsize=(8.6, 2.75)); a.axhspan(-34, 0, color="#dcc9a3"); a.axhline(0, color="#6b5433", lw=1.5); c, s = math.cos(math.pi / 4), math.sin(math.pi / 4); P = lambda t: (-t * c, t * s)      # t mm along the drill from the ground, handle up and left, point down and right
    x0, y0 = P(-42); x1, y1 = P(52); a.plot([x0 - 4 * c + 4 * c, x1], [y0, y1], color="#2a5d9f", lw=9, solid_capstyle="butt")
    for t in range(-36, 22, 9): p, q = P(t), P(t + 5); a.plot([p[0] - 6 * s, q[0] + 6 * s], [p[1] - 6 * c, q[1] + 6 * c], color="#17395f", lw=3)
    a.plot([x0, x0 + 5 * c], [y0, y0 - 5 * s], color="#2a5d9f", lw=3); a.plot(0, 3, "o", ms=11, mfc="none", mec="#c0392b", mew=2.5); a.plot([3, 92], [3, 5], color="#c0392b", lw=2); a.add_patch(plt.Rectangle((92, -1), 26, 12, fc="#eeeeee", ec="#333333")); a.text(105, 5, "scale", ha="center", va="center", fontsize=10)
    a.annotate("", (152, 5), (120, 5), arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=3, mutation_scale=22)); a.text(136, 11, "pull, level", ha="center", fontsize=10); a.text(-44, 36, "thick end leans\naway from you", ha="right", va="center", fontsize=10); a.text(38, -26, "the point looks towards you", fontsize=10, va="center"); a.annotate("cord right at the ground", (1, 7), (22, 30), fontsize=10, arrowprops=dict(arrowstyle="-", color="#555555"))
    a.set_xlim(-100, 160); a.set_ylim(-36, 46); a.set_aspect("equal"); a.axis("off"); f.savefig(H + "/pull.png", dpi=190, bbox_inches="tight", pad_inches=.02)
n = lambda x: "0" if x < .05 else f"{x:.1f}"
def span(g, k): lo = min(J[f"{g}|{s}"]["loose"][k][1] for s in (0, 1)); hi = max(J[f"{g}|{s}"]["firm"][k][1] for s in (0, 1)); return n(hi) if n(lo) == n(hi) else f"{n(lo)} to {n(hi)}"
T = "\n".join(f"| {m} | " + " | ".join(span(g, k) for k in (1, 2, 3, 4)) + " |" for m, g in (("Ordinary garden ground", "settled loam"), ("Lawn, hard ground", "firm lawn"), ("Bed, dug that day", "dug bed"), ("Damp sand", "damp sand"), ("Dry sand", "dry sand")))
st = {L: J["stress"]["3"][str(L)][0] for L in (20, 30, 50)}
row = lambda a: f"| {a} | | | tilted / came out / still in | |"
md = f"""# Pull it there: what does the drill hold where it stopped?

**The back side of the drill test, about 10 more minutes (a guess). Do it in the same garden visit.** We found nobody who has measured this for a small drill. **You need:** the drill, the luggage scale, 1 m of cord that does not stretch, ruler, phone, glasses. **No luggage scale?** The thin stick of PULL_WITHOUT_A_SCALE, folder docs/build/HAVE_IT. Not built yet? Do the drill test without this page.

![Cord, drill and scale](pull_there/pull.png)

1. **After each of the 3 tries with 150 g on ordinary ground, right way round:** write the depth. **Leave the drill in.** Do not press it, do not turn it.
2. Loop the cord round the drill **right at the ground.** Hook the scale in, zero it.
3. Stand on the side the **point** looks to. The thick end leans away from you, like a tent peg.
4. Pull **level, low and slowly,** about 5 seconds. Film the scale. Write the **highest** number.
5. **Stop at 3 kg,** or when the drill has moved 2 cm. Write what happened. Then a new spot.

**Did it stop before 5 cm at 150 g? Then this is not extra:** do the same after the 3 tries with 1 kg. There the drill should sit deeper, and that tells the most.

| Try | Depth, mm | Highest, kg | What happened | Point whole? |
|---|---|---|---|---|
{row("150 g, 1")}
{row("150 g, 2")}
{row("150 g, 3")}
{row("1 kg, 1")}
{row("1 kg, 2")}
{row("1 kg, 3")}

**What we expect, in kg, for ONE drill.** Calculated on 24 December 2026, before any pull. Left number: the top 2 cm are loose. Right: they are firm. Both are for the middle garden, yours can lie outside.

| Ground | 2 cm deep | 3 cm | 5 cm | 6 cm, all the way in |
|---|---|---|---|---|
{T}

**What it means for the dart.** 5 cm deep the dart should hold **2 to 6 times** what one drill holds (calculated): it has two, and they cannot tip over so easily.

- **Stopped before 2 cm:** the scale will hardly move. The dart cannot hold a rover in this soil.
- **5 cm deep, under 0.2 kg:** the dart holds about 1 kg at most. Not worth finishing for this soil.
- **5 cm deep, 0.2 to 2 kg:** open. Take your number times 2 and times 6, the dart should lie between.
- **5 cm deep, over 2 kg:** the dart should hold 4 kg or more there. The soil is good enough, only the depth is the problem.
- **Much more than our table:** our sums are too strict. Good news, write it down just the same.

**Careful.** Glasses on, face not behind the cord: it can jump. No cable plans yet: not deeper than 5 cm. **Does the drill break?** At 3 kg the plastic carries about {st[50]:.0f} MPa at 5 cm depth, {st[30]:.0f} at 3 cm and {st[20]:.0f} at 2 cm, there only in the thin point. Plain PLA should part at about 25 (a guess; one study found only 5). So the thick part should hold, **the thin point may snap: look at it after each pull.** Cord higher than the ground bends the drill more.
"""
if __name__ == "__main__":
    picture(); open(D + "/PULL_IT_THERE.md", "w").write(md); import sheet
    sheet.CSS = sheet.CSS.replace("font:9.8pt/1.28", "font:9.6pt/1.25").replace("height:16pt", "height:15pt") + 'img[src*="pull.png"]{width:70%}'; sheet.pdf("PULL_IT_THERE")
