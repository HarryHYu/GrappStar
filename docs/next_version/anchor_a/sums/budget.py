"""Weight, throw, winch, stress, and two simple second opinions on the hold. Reads the masses that the drawings wrote."""
import json, math, os, numpy as np
from from_cad import anchor, head, S
from ideas import plate, wall, MID
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl"); an = json.load(open(H+"/masses_anchor.json")); la = json.load(open(H+"/masses_launcher.json"))
if __name__ == "__main__":
    print("\n=== WEIGHT, g. D data sheet, C from the drawing's volume, G guess")
    L = {"printed launcher parts (C)": sum(v for k, v in la.items() if "tube" not in k), "two carbon tubes 8 x 6 x 422 (C)": la["two carbon tubes"], "winch motor 20 mm, 488:1 (D)": 47, "two of the present springs (47 g each, project)": 94,
         "small servo (G)": 10, "motor driver and wires (G)": 15, "screws, inserts, hinge pin (G)": 15, "line 6 m, rubber band (G)": 4}
    for k, v in L.items(): print(f"  {k:45}{v:6.0f}")
    l = sum(L.values()); print(f"  launcher and winch together{'':20}{l:6.0f}")
    for h in ("wide", "firm"): t = l+an[h]["total"]; print(f"  with {h} head {an[h]['total']:.0f} g: {t:.0f} g, with 20 % reserve {1.2*t:.0f} g (rival 793 g measured: {t/793*100:.0f} to {1.2*t/793*100:.0f} %)")
    print("\n=== THROW, two springs, each 4.0 N + 0.114 N/mm, drawn 165 mm (maker allows 302)")
    x = .165; E = 2*(4*x+.5*114*x*x); print(f"  spring force {2*(4+114*x):.0f} N, energy {E:.2f} J")
    for h in ("wide", "firm"):
        M = (an[h]["total"]+la["sled"]+94/3)/1e3
        for eff in (.6, .85):
            v = math.sqrt(2*E*eff/M); a = math.radians(40); y0 = .3; R = v*math.cos(a)/9.81*(v*math.sin(a)+math.sqrt((v*math.sin(a))**2+2*9.81*y0)); print(f"  {h}: {v:.1f} m/s, {R:.1f} m, {.5*an[h]['total']/1e3*v*v:.1f} J in the flying anchor (losses {100-eff*100:.0f} %)")
    print("\n=== WINCH, gearbox limit 5 kg cm = 0.49 N m, stall 25 kg cm (so the current must be limited!), 28 turns a minute without load")
    for n, r in (("empty spool", 4.9), ("4 m on it (2.5 layers more)", 6.4)): print(f"  {n}: {.49/r*1e3:.0f} N, about {28*.8*2*math.pi*r/600:.1f} cm/s")
    print("\n=== STRESS at 100 N pull, printed carbon nylon, 80 MPa used in the project (flat print, kedge/DART_PHYSICS31.md)")
    for h in ("wide", "firm"):
        p = head(h); b = math.radians(p.beta); lev = .5*p.L*math.sin(b); hh = p.sh*.9; Z = p.st*hh**2/6; Zs = hh*p.st**2/6; arm = p.S-65
        w = p.root/2*.42; Zf = (p.L*.8)*p.t**2/6
        print(f"  {h}: shank in the pull plane {100*lev/Z:.0f} MPa; line 6 deg from the side {100*math.sin(math.radians(6))*arm/Zs:.0f} MPa, 12 deg {100*math.sin(math.radians(12))*arm/Zs:.0f} MPa; fluke wing without ribs {50*w/Zf:.0f} MPa; screws {100*lev/44/2:.0f} N each")
    print("\n=== HOLD, second opinions (N)")
    c1 = 26/(15.5e3*.0715*.0903*.0715); c2 = 75/(15.5e3*.11*.10*.11)
    for h in ("wide", "firm"):
        a, _ = anchor(head(h)); A = a.Lf*a.wf
        print(f"  {h}: dry sand, scaled from the ship model {c1*15.5e3*A*a.Lf:.0f}, from the plough {c2*15.5e3*A*a.Lf:.0f}")
        for z in (.1, .15): print(f"     static wedge / wall, point {z*1000:.0f} mm deep: "+", ".join(f"{k} {plate(z, a.Lf*math.sin(math.radians(a.beta)), a.wf, *s, a=a.beta):.0f} / {.5*wall(max(0, z-a.Lf*math.sin(math.radians(a.beta))), z, a.wf, *s):.0f}" for k, s in MID.items()))
