"""THE EXAM for wheel_sum.py, written and committed BEFORE the first run (24 December 2026).   python exam.py   writes exam.txt
PASS MARK. Pull within 30 % on at least 3 of 4 independent laboratories. Per laboratory: the middle one (median) of all |sum - measured| / |measured| at slip 0.15 to 0.75 is 0.30 or less.
   Nothing in wheel_sum.py was fitted to these pulls, and nothing may be changed after the first run and still be called this exam.
   Only shown, not part of the mark: wheels that turn too slowly (slip below 0), depth, the old sum without the two small wheel and slip corrections.
IF IT FAILS: no number for the rover from this sum.
EVEN IF IT PASSES: all four tests are wheels that found their own depth (0.5 to 3 cm). None was dug in to the axle. That stays a step without a test.
WHAT I KNEW BEFORE: laboratory A's own sum of the same kind (without our corrections) lies up to about 30 % under its pulls, and I ran our old sum against THAT SUM to check my code and to find the unit of its table.
   Laboratory B's authors write that their own sum of this kind is poor for slip below 0.  Expected: 2 or 3 of 4 pass.
Pulls read off the figures by eye: good to about 0.5 N (A, B: 1.5 N; D: 0.01 of the load)."""
import os, statistics as st, sys; sys.dont_write_bytecode = True
import wheel_sum as M
H = os.path.dirname(os.path.abspath(__file__))
# soil = kc, kphi (N, m), n, cohesion Pa, friction angle, K m
TOYOURA = (0, 5e6, 1.7, 0, 38, .03)          # table 2 of A. The unit of kphi is unclear there: 5e6 makes our old sum repeat all three sinking curves of THEIR sum (figure 10), not their measurements
LAB = {
 "A two wheeled test cart, Toyoura sand, 11.6 / 20.2 / 32.7 cm": dict(link="Sutoh, Yusa, Nagatani, Yoshida: Traveling Performance Evaluation for Planetary Rovers on Weak Soil, 2010, https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf, figure 8, tables 1 and 2", soil=TOYOURA, load=29.4, runs=[
    dict(r=.058, b=.1, rib=.005, pull={.20: 2.05, .305: 3.07, .465: 4.1, .61: 5.1, .74: 6.1}), dict(r=.101, b=.1, rib=.009, pull={.17: 5.1, .23: 6.1, .32: 7.1, .50: 8.1, .60: 9.1, .73: 10.06}),
    dict(r=.1635, b=.1, rib=.015, pull={.155: 8.1, .22: 9.1, .32: 10.06})]),
 "B smooth wheel 26 cm, builder's sand": dict(link="arXiv 1901.10667, figures 11 and 12, tables 1 and 2", soil=(-2.05e4, 3.13e6, 1.0, 1500, 34, .015), load=130., runs=[      # K 0.015: the authors' second value; they call the shear box value 0.0006 unrealistic
    dict(r=.13, b=.16, rib=0, pull={.3: 18, .5: 22, .7: 25}, back={-.3: -38, -.5: -51, -.7: -60}, depth={.3: 18, .5: 21, .7: 29})]),
 "C smooth wheel 31 cm, soft test sand": dict(link="Ding and others, IROS 2013, figure 5, wheel Wh34", soil=(15.6e3, 2.4074e6, 1.10, 250, 31.9, .0114), load=80., runs=[
    dict(r=.15735, b=.165, rib=0, pull={.2: 15, .3: 15.5, .4: 15, .5: 15, .6: 15}, back={-.2: -21, -.4: -32, -.6: -46}, depth={.2: 9.5, .4: 15.4, .6: 17.6})]),
 "D wheel 20 cm with 2 cm ribs, Toyoura sand": dict(link="Space Science Reviews 2025, s11214-025-01164-8, figure 5a", soil=TOYOURA, load=24.5, runs=[
    dict(r=.1, b=.08, rib=.02, pull={s: q*24.5 for s, q in {.185: .302, .286: .319, .388: .357, .49: .396, .592: .52}.items()})])}
def run():
    o = []; passed = 0
    for name, L in LAB.items():
        o += ["", name, "  "+L["link"]]; e = []; old = []
        for u in L["runs"]:
            g = lambda s, c=True: M.wheel(L["load"], u["r"], u["b"], s, L["soil"], u["rib"], c)
            for s, q in {**u.get("back", {}), **u["pull"]}.items():
                f, z, _ = g(s); f0 = g(s, False)[0]; f, f0, q = f, f0, q/L["load"]; d = u.get("depth", {}).get(s)
                if s > 0: e.append(abs(f-q)/abs(q)); old.append(abs(f0-q)/abs(q))
                o.append(f"  wheel {u['r']*200:4.1f} cm, slip {s:+.2f}: measured {q:+.2f} of the load, sum {f:+.2f}, old sum {f0:+.2f}   depth {z*1000:3.0f} mm"+(f", measured {d:g}" if d else "")+("" if s > 0 else "   (not in the mark)"))
        ok = st.median(e) <= .30; passed += ok; o.append(f"  middle error {st.median(e)*100:.0f} %, worst {max(e)*100:.0f} %: {'PASS' if ok else 'FAIL'}   (old sum, only shown: {st.median(old)*100:.0f} %)")
    o += ["", f"RESULT: {passed} of 4 laboratories. The mark was 3. {'PASSED' if passed >= 3 else 'FAILED'}"]; return "\n".join(o).strip()+"\n"
if __name__ == "__main__": t = run(); open(H+"/exam.txt", "w").write(t); print(t)
