"""How much weaker is the black dart when its layers stick badly?   python round11/layers.py [out39 phys39] -> checks/layers.txt     CALCULATED from calc37.json and four runs of legfe37.py
20 MPa = what calc37 allows for the rope's post, 30 = what it allows for the leg's ring (two different numbers for the same plastic, so all are shown), 12 = badly dried roll."""
import sys, json, os; H = os.path.dirname(os.path.abspath(__file__)); O, R = sys.argv[1:3] if len(sys.argv) > 2 else (H+"/../out39", H+"/../phys39")
L = json.load(open(R+"/calc37.json"))["stresses_75N_and_landing"]; g = lambda s: next(v for k, v in L.items() if k.startswith(s)); o = []; say = lambda t="": (o.append(t), print(t)); LAY = (30, 20, 12); EQ, S70 = .305, .427
RING = json.load(open(H+"/checks/ring_layers.json"))                                    # leg_hex -> worst stress between the layers at 0.305 N m a side
row = lambda n, m: say(f"{n:112s}"+"".join(f"{a/m:7.2f}{'!' if a/m < 1.2 else ' '}" for a in LAY)); say(f"{'times safe when the layers hold (MPa)':112s}"+"".join(f"{a:7d} " for a in LAY))
p = g("line tie post, the range")["sigma_pinned_MPa"]; row(f"rope's post, winch at its strongest, 75 N ({p:.1f} MPa)", p); row(f"rope's post, hand test 80 N ({p*80/75:.1f} MPa)", p*80/75); row(f"rope's post, winch's limit 55 N ({p*55/75:.1f} MPa)", p*55/75)
row("block under the post, 75 N", g("tie block root")["sigma_peak_MPa"])
for n, d in (("as drawn and thin printer", "0.06"), ("normal printer", "0.09"), ("fat by 0.2", "0.14"), ("fat by 0.3", "0.15")):
    s = RING[d]; row(f"leg's ring, {n} (leg_hex {d}), dart rocks back on the leg, 70 % on one side", s*S70/EQ); row(f"   the same, motor alone lifts the dart (0.21 N m together)", s*.105/EQ); row(f"   the same, hand test 0.25 kg at the leg's end (0.30 N m together)", s*.15/EQ)
row("arm's round shafts at a hard landing (only partly between the layers)", g("coupler torsion at landing")["tau_MPa"]/.6); row("drill's sleeve, new shape, bucket test 5 kg (12 MPa, PROOF_LOAD.md of the dart team)", 12.1); row("   the same, if the drill is stiffer than we think (15 MPa)", 15.1)
for n, m in (("40 N of rope, both drills, best case (8 MPa, SOCKET.md)", 8.), ("40 N of rope, both drills, worst case (10 MPa)", 10.), ("40 N of rope, ONE drill alone, best case (11 MPa)", 11.), ("40 N of rope, ONE drill alone, worst case (14 MPa)", 14.)): row("   the same, "+n, m)
say("! = under 1.2 times safe. The rope's post is the careful case (ends free to turn); with stiff ends it sees a third to a half less."); say(); say(f"arm's stop at 75 N: the load runs along the layers, {g('arm horn root bending')['SF']} times safe with any of the three")
c = g("leg drive chain")["links"]; k = next(v for n, v in c.items() if n.startswith("1 coupler"))["capacity_with_friction_Nm"]
say(f"which breaks first at the leg? The small six-sided piece lets go at about {k:.2f} N m a side (with rubbing). The ring sees then "+", ".join(f"{RING[d]*k/EQ:.0f} MPa (leg_hex {d})" for d in ("0.06", "0.09", "0.14"))+": with layers of 20 the small piece goes first, as wanted, with 12 the leg itself")
open(H+"/checks/layers.txt", "w").write("\n".join(o)+"\n")
