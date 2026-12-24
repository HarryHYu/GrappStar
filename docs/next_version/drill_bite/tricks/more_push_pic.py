"""The picture of ../MORE_PUSH.md from more_push.json: python more_push_pic.py -> ../img/more_push.png"""
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import more_push as M, pic, sit, math, numpy as np; plt = pic.plt
J = {w["key"]: w for w in json.load(open(HERE + "/more_push.json"))["ways"]}; C = {"dart": "#2a78d6", "rover": "#eb6834", "shape": "#1baf7a", "now": "#8a8a86"}
ROW = [("Rope 3 N", "rope 3 N", "rover", "slides the dart, then tips it"), ("Rope 2 N", "rope 2 N", "rover", "slides the dart; good after 1 cm"), ("Sitting on its tail", "tail sitting", "dart", "needs a first bite and 2 N of rope"),
       ("Leg out and rope 1 N", "leg out, rope 1 N", "dart", "best way that can work from the start"), ("Rope 1 N, arms stop at 60 degrees", "arms stop at 60 deg, rope 1 N", "shape", ""), ("Rope 1 N", "rope 1 N", "rover", "the plan so far"),
       ("100 g more at the tail end", "100 g more at the tail end", "shape", ""), ("Leg out in front of the nose", "leg out in front of the nose", "dart", ""), ("Arms stop at 60 degrees", "arms stop at 60 deg", "shape", ""), ("Now, rope slack", "now, slack rope", "now", ""), ("100 g more in the nose", "100 g more in the nose", "shape", "helps nothing")]
old = pic.part
def part(n, th):
    v, q, r = old(n, th)
    if "leg_coupler" in n or n in ("righting_leg", "leg_shaft"): x, z = v[:, 0] - 33, v[:, 2] - 14.5; c, s = math.cos(math.radians(178)), math.sin(math.radians(178)); v = np.c_[33 + x * c - z * s, v[:, 1], 14.5 + x * s + z * c]
    return v, q, r
if __name__ == "__main__":
    f, (a, b) = plt.subplots(1, 2, figsize=(13, 4.9), dpi=170, gridspec_kw=dict(width_ratios=[1.15, 1.6])); T = "#2b2b29"
    pic.part = part; M.leg_out(); pic.H2 = sit.H2; g = sit.pose(sit.STOP, False); q = pic.draw(a, sit.STOP, g, 0, 0); M.reset()
    a.fill_between([-230, 135], -16, 0, color="#dcc9a6", lw=0); a.plot([-230, 135], [0, 0], color="#7a5c33", lw=1.5)
    a.annotate("", (q[0] - 45, q[1] + 6), q, arrowprops=dict(arrowstyle="-|>", color=T, lw=2.4, mutation_scale=16)); a.text(q[0] - 14, q[1] + 13, "rope, 1 N", fontsize=11, color=T, ha="right")
    a.text(70, 62, "leg out,\nin front of\nthe nose", fontsize=11, color=T, ha="center"); a.annotate("", (74, 14), (72, 58), arrowprops=dict(arrowstyle="-", color=T, lw=1)); a.text(-165, 18, "drills", fontsize=11, color=T, ha="center"); a.plot([-148, -122], [20, 13], color=T, lw=1)
    a.set_title("The best way to start (calculated, never tried)", fontsize=12, color=T); a.set_xlim(-230, 135); a.set_ylim(-45, 150); a.set_aspect("equal"); a.axis("off")
    for i, (n, k, c, note) in enumerate(ROW[::-1]):
        m = J[k]["mean"]; b.barh(i, m, .62, color=C[c]); b.text(m + 3, i, f"{m:.0f} g" + (f"   {note}" if note else ""), va="center", fontsize=10.5, color=T)
    b.set_yticks(range(len(ROW)), [r[0] for r in ROW[::-1]], fontsize=11, color=T); b.set_xlim(0, 262); b.set_xlabel("push on each drill along the drill, grams, average over the first 2 cm", fontsize=10.5, color=T); b.tick_params(length=0, colors=T);
    for s in ("top", "right", "bottom", "left"): b.spines[s].set_visible(False)
    b.legend([plt.Rectangle((0, 0), 1, 1, color=C[k]) for k in ("rover", "dart", "shape")], ["rover's program only", "dart's program (some with the rover's)", "needs a new shape"], loc="lower right", frameon=False, fontsize=10.5)
    f.tight_layout(pad=.8); f.savefig(os.path.join(HERE, "../img/more_push.png"))
