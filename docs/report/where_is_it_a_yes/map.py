"""Where is a pull clearly enough?  python map.py  -> map.png and numbers.txt. All CALCULATED from GUESSED shares (which_ground/pull.py). Nothing was tested.
clearly enough: the pull is at least the need at the HIGH end of the guessed range. perhaps: between low and high end. clearly not: under the low end."""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../next_version/which_ground"))
from pull import TURN, share
G = {"Earth": 9.81, "Mars": 3.71, "Moon": 1.62}; SLOPES = (0, 5, 10, 15); PULLS = (10, 20, 40)
def need(m, g, b, k, turning):
    b = math.radians(b); r = TURN[k] if turning else share(m, k); return m*g*(r*math.cos(b)+math.sin(b))
def limit(p, g, b, k, turning):
    """heaviest mass (everything that moves) whose need, at end k of the range, is not over the pull p"""
    if need(1e4, g, b, k, turning) <= p: return math.inf
    lo, hi = 1e-3, 1e4
    for _ in range(80):
        mid = math.sqrt(lo*hi); lo, hi = (mid, hi) if need(mid, g, b, k, turning) <= p else (lo, mid)
    return lo
def verdict(p, m, g, b, turning): return "yes" if need(m, g, b, 2, turning) <= p else "perhaps" if need(m, g, b, 0, turning) <= p else "no"
# (label, everything that moves in kg, world where it drove, was sent, or was tested). Sources: HOW_HARD_SOURCES.md
ROVERS = (("A", 4.7, "Earth"), ("B", 10, "Earth"), ("C", 10.9, "Earth"), ("D", 15, "Earth"), ("E", 10.6, "Mars"), ("F", .228, "Moon"), ("G", 5, "Moon"), ("H", 10, "Moon"), ("I", 26, "Moon"))
HOLD = {"our dart": {"Earth": (6, 6), "Mars": (2.58, 3.98), "Moon": (1.84, 2.65)}, "2025 plough, 250 g": {"Earth": (58, 90), "Mars": (29.6, 44.3), "Moon": (19.6, 25.7)}}
# hold in the loosest dry ground of each world. Earth: 6 N calculated; 58 to 90 N the five level pulls, measured. Mars loose drift, Moon soft crater rim: calculated, next_version/moon_mars/src/hold.json
SETS = (("today", 6.6, 6), ("half way, 104 g scoop", 3.4, 30), ("light, 104 g scoop", .84, 30), ("2025 team, plough", .793, 75), ("2025 team, worst of their pulls", .793, 58))
def text():
    o = ["LIMITS: heaviest mass in kg, launcher included: clearly enough up to / best guess / perhaps up to"]
    for t in (True, False):
        for w, g in G.items():
            for b in SLOPES:
                o.append(f"{'turning' if t else 'dead':8s}{w:6s}{b:3d} deg  "+"   ".join(f"{p} N: {limit(p,g,b,2,t):.2f} / {limit(p,g,b,1,t):.2f} / {limit(p,g,b,0,t):.2f}" for p in PULLS))
    o.append("\nHOW LIGHT: limit minus rover, kg left for the whole set, level, wheels turning. high end of the range / best guess")
    for w, g in G.items():
        for p in (6, 10, 20, 40, 58, 75, 90):
            o.append(f"{w:6s}{p:3d} N  "+"   ".join(f"{m} kg rover: {limit(p,g,0,2,True)-m:+.2f} / {limit(p,g,0,1,True)-m:+.2f}" for m in (5, 10, 20)))
    o.append("\nPULL that is clearly enough for rover plus set, level, wheels turning, N (best guess)")
    for w, g in G.items():
        for s in (.8, 3.4, 6.6): o.append(f"{w:6s} set {s} kg  "+"   ".join(f"{m} kg: {need(m+s,g,0,2,True):.0f} ({need(m+s,g,0,1,True):.0f})" for m in (5, 10, 20)))
    o.append("\nSETS on Earth, level, turning: heaviest rover, clearly / best guess")
    for n, s, p in SETS: o.append(f"{n:34s} {s} kg, {p} N: {limit(p,9.81,0,2,True)-s:+.1f} / {limit(p,9.81,0,1,True)-s:+.1f}")
    o.append("\nROVERS, level, nothing on them: turning / dead at 10, 20, 40 N; need turning low, best, high")
    for n, m, w in ROVERS:
        g = G[w]; o.append(f"{n} {m} kg {w:6s} "+"  ".join(f"{p}: {verdict(p,m,g,0,True)}/{verdict(p,m,g,0,False)}" for p in PULLS)+"   "+"/".join(f"{need(m,g,0,k,True):.0f}" for k in range(3))+f" N; with 0.8 kg on it at 40 N: {verdict(40,m+.8,g,0,True)}")
    o.append("\nHOLD of an anchor in loose ground: heaviest mass clearly enough / best guess, at the low hold")
    for n, d in HOLD.items():
        for w, (lo, hi) in d.items(): o.append(f"{n:20s}{w:6s}{lo} to {hi} N: {limit(lo,G[w],0,2,True):.1f} / {limit(lo,G[w],0,1,True):.1f} kg")
    o.append("\nROVERS with 0.8 kg on them, level, turning: need at the high end; verdict for the plough. If the high end were 1.0 of the weight and not 0.8: at 40 N")
    for n, m, w in ROVERS:
        q = need(m+.8, G[w], 0, 2, True); lo, hi = HOLD["2025 plough, 250 g"][w]; o.append(f"{n} {w:6s}{q:.1f} N, plough: {'yes' if q <= lo else 'perhaps'}; with 1.0: {q/.8:.1f} N, 40 N: {'yes' if q/.8 <= 40 else 'perhaps'}")
    return "\n".join(o)+"\n"
def draw(SLOPES=SLOPES, name="map.png", height=8.6):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Patch
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11, "hatch.linewidth": .8})
    short = height < 7                             # the sheet HOW_HARD_TO_PULL: pull in kg on a luggage scale (10 N is about 1 kg), no rovers
    YES, MAY, NO, INK = "#1c5cab", "#b7d3f6", "#efeeea", "#222"
    f, A = plt.subplots(2, 3, figsize=(12, height), sharex=True, sharey=True)
    for i, t in enumerate((True, False)):
        for j, (w, g) in enumerate(G.items()):
            a = A[i][j]; y = 0; ticks = []
            for b in SLOPES:
                for p in PULLS:
                    x1 = min(max(limit(p, g, b, 2, t), .5), 50); x2 = min(max(limit(p, g, b, 0, t), .5), 50)
                    a.barh(y, 49.5, left=.5, height=.86, color=NO)
                    if x2 > .5: a.barh(y, x2-.5, left=.5, height=.86, color=MAY, hatch="////", edgecolor="white", linewidth=0)
                    if x1 > .5: a.barh(y, x1-.5, left=.5, height=.86, color=YES)
                    ticks.append((y, f"{p} N" if not short else f"{p//10} kg")); y += 1
                a.text(.52, y-3-.52, "level" if b == 0 else f"{b}° uphill", ha="left", va="bottom", fontsize=10, color=INK); y += 1.0
            a.set_xscale("log"); a.set_xlim(.5, 50); a.set_ylim(y-1.0, -3.1 if i == 0 and not short else -1.5)
            a.set_xticks([.5, 1, 2, 5, 10, 20, 50], ["  0.5", "1", "2", "5", "10", "20", "50  "]); a.minorticks_off()
            a.set_yticks([q[0] for q in ticks], [q[1] for q in ticks]); a.tick_params(length=0, colors=INK)
            for s in a.spines.values(): s.set_visible(False)
            a.vlines((1, 2, 5, 10, 20), -.5, y-1.2, color="#777", lw=.5, alpha=.45)
            if i == 0:
                a.set_title(w, fontsize=15, fontweight="bold", color=INK, loc="left", pad=4 if short else 20)
                L = {}
                for n, m, q in ROVERS:
                    m = round(m+.8, 2)                         # with a set of 0.8 kg, as in the table
                    if q == w and m >= .5: L.setdefault(m, []).append(n)
                L = [(m, ",".join(n)) for m, n in L.items()]
                if w == "Earth": L = [(5.5, "A"), (10.8, "B"), (11.7, "C"), (15.8, "D")]
                for m, n in L if not short else ():
                    a.plot(m, -1.5, "v", color=INK, ms=7, clip_on=False); a.text(m*(.94 if n == "B" else 1.08 if n == "C" else 1), -1.95, n, ha="center", va="bottom", fontsize=11, fontweight="bold", color=INK)
            else: a.set_xlabel("everything that moves, kg (rover + launcher)", color=INK)
        A[i][0].set_ylabel(("wheels TURN" if short else "own wheels TURN slowly") if t else "wheels DEAD", fontsize=14, fontweight="bold", color=INK, labelpad=10)
    f.legend(handles=[Patch(fc=YES, label="enough even at the high end of our guess"), Patch(fc=MAY, hatch="////", ec="white", label="perhaps"), Patch(fc=NO, label="clearly not")], loc="upper center", ncol=3, frameon=False, fontsize=13, bbox_to_anchor=(.52, .93 if short else .945))
    f.suptitle("Would this pull free a rover dug into loose dry sand?  Calculated from guessed numbers, not tested", fontsize=14.5, color=INK, y=.985)
    f.text(.52, .015, "The pull is only there if an anchor holds that much and the winch gives it. Damp sand is missing: we have no sum for the pull needed there.", ha="center", fontsize=11, color=INK)
    f.subplots_adjust(left=.095, right=.985, top=.79 if short else .85, bottom=.155 if short else .095, wspace=.05, hspace=.06); f.savefig(os.path.join(H, name), dpi=130); plt.close(f)
if __name__ == "__main__":
    s = text(); open(os.path.join(H, "numbers.txt"), "w").write(s); print(s); draw(); draw((0, 15), "map_short.png", 5.6)
