"""Hand sums for the kit. python sums.py
1 does it go in (model of ../soil_hardness, measured hardness), 2 turning force against the motor, 3 bending of the screw, 4 hold, 5 tipping and wobble of the slide."""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "soil_hardness"))
from kit import *; import model as mo; from stick import stick
STOP, STALL = .13, (.26, .36)            # stop with 12 V; stall at 12 V from the project's motor values (kedge/dart_model.py: 0.35 A at 8 V, gears 50 to 70 %)
shape = mo.shape(lambda s: float(core_r(s*1e3))*2e-3, lambda s: 2e-3*(float(core_r(s*1e3))+(OUT/2-float(core_r(s*1e3)))*min(1, max(0, (s*1e3-POINT['short'][2][0])/(POINT['short'][2][1]-POINT['short'][2][0])))), 0, .1)
if __name__ == "__main__":
    W = 1.55+(28.1+2.2+12.9+8.3+10)/1e3; push = W*9.81; fr = push*.25*2.6e-3; out = {}
    print(f"push: full 1.5 l bottle 1.55 kg + slide {W-1.55:.2f} kg = {push:.1f} N. Rubbing under the motor floor {fr:.3f} N m (friction 0.25 at 2.6 mm)")
    print("\n1 and 2. 60 soils of each kind, MEASURED hardness. strict: the core pushes all soil aside / kind: the thread carries it up. Depth in mm: middle (10 to 90 %), share all the way in, what stops it")
    for who, Tm in (("motor at 12 V, stopped at 0.13 N m", STOP-fr), ("by hand, up to 0.5 N m", .5)):
        for P in ((push, 7.) if who[0] == "m" else (push,)):
            for nm in ("dug bed", "settled loam", "firm lawn", "damp sand", "dry sand"):
                r = []
                for kind in (False, True): q = [mo.run(so, shape, .002, .1, P, Tm, 1., kind) for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm])]; d = np.array([x[0] for x in q])*1e3; w = [x[1] for x in q]; r.append(f"{np.median(d):3.0f} ({np.quantile(d,.1):3.0f}-{np.quantile(d,.9):3.0f}) {np.mean(d>99)*100:3.0f} % {max(set(w), key=w.count):14s}"); out[who[0], round(P), nm, kind] = float(np.mean(d > 99))
                print(f"  {who}, push {P:4.1f} N, {nm:13s} strict {r[0]} | kind {r[1]}")
    for nm, c in (("dug bed", 2e3), ("settled loam", 5.5e3), ("firm lawn", 12e3)):
        s = np.linspace(0, .1, 400); D = np.array([shape["out"][min(int(x/.5e-3), 399)] for x in s]); T = np.trapezoid(.8*c*math.pi*D**2/2, s); print(f"  by hand formula, {nm}: {T:.3f} N m of {STOP} (plus {fr:.3f} rubbing), stall {STALL[0]} to {STALL[1]}")
    print("\n3. Bending. Z of the core with its flat side:")
    r, f = CORE/2, FLAT; y = np.linspace(-f, r, 4001); w = 2*np.sqrt(np.maximum(r*r-y*y, 0)); A = np.trapezoid(w, y); yc = np.trapezoid(w*y, y)/A; I = np.trapezoid(w*(y-yc)**2, y); Z = I/max(r-yc, yc+f); I2 = np.trapezoid(w**3/12, y); Z2 = I2/r; print(f"  {Z:.0f} mm3 toward the flat side, {Z2:.0f} across it (full round {math.pi*r**3/4:.0f})")
    for F in (30, 49, 60):
        for how, k in (("early lever 0.25 L", .25), ("0.35 L", .35), ("0.40 L", .40)): print(f"  {F} N, {how}: {F*k*DEEP/min(Z,Z2):.0f} MPa", end=";")
        print()
    cz = {}; 
    print("\n4. Hold, upright stick as thick as the thread, level pull at the ground (kedge/soil/stick.py). Middle soil: Hansen / Broms, N. Dry sand x 1.5")
    for nm, (c, ph, g) in {"dry sand": (0, 33, 15.5e3), "damp sand": (1200, 34, 16.5e3), "dug bed": (2000, 28, 12.5e3), "settled loam": (5000, 30, 16e3), "firm lawn": (12000, 32, 16.5e3)}.items():
        print(f"  {nm:13s}", ", ".join(f"{L*1e3:.0f} mm deep {stick(L, OUT/1e3, c, ph, g, 'hansen')*(1 if c else 1.5):4.0f} / {stick(L, OUT/1e3, c, ph, g, 'broms')*(1 if c else 1.5):3.0f}" for L in (.1, .075, .05)))
    print("\n5. Tipping. Foot 116 x 120 mm; full bottle (weight point 125 mm above the tray) on the carriage")
    for dz, t in ((WAY, "start"), (0, "end")): z = (1.55*(Z_TRAY+TRAY+dz+125)+.08*(Z_TRAY+dz)+.09*60)/(1.55+.17); print(f"  {t}: weight point {z:.0f} mm high, tips at {math.degrees(math.atan(58/z)):.0f} degrees of slope or a push of {(1.68*9.81)*58/(Z_TRAY+TRAY+dz+200):.1f} N near the top of the bottle")
    I = RD*RW**3/12; Ly = Z_TRAY+WAY-SOCKET; k = 2*3*3000*I/Ly**3; print(f"  two rails held only at the foot, carriage at the top: give {1/k:.1f} mm for each N to the side (x), {1/(2*3*3000*RW*RD**3/12/Ly**3):.1f} (y)")
    print(f"  turning back: the motor turns the slide with {STOP} N m until the stop, {STALL[1]} at stall. Foot 62 mm from the middle: {STOP/.062:.1f} N at each end; weight of slide alone {.14*9.81:.1f} N x friction 0.5 is not enough. One hand or a stone of 1 kg on the foot is")
    print(f"  coupler lock: 2 screws pressed with about 300 N each, friction 0.15, both sides: {2*2*300*.15*SHAFT_D/2e3:.2f} N m against {STOP} at the stop and {STALL[0]} to {STALL[1]} at stall: at stall it may slip")
    print("\n6. Which breaks first when it turns? Twisting, MPa, at the stop / at the largest stall. PLA gives way in shear at roughly 30 (GUESSED)")
    for n_, W in (("core", .19*(CORE)**3), ("six sided head with its screw hole", .19*HEX**3-TAP*HEX**2/6), ("short point jammed 14 mm behind its end", math.pi*2.5**3/2), ("long point jammed 16 mm behind its end", math.pi*2.1**3/2)): print(f"  {n_:42s} {STOP*1e3/W:4.1f} / {STALL[1]*1e3/W:4.1f}")
    Kt = (8-.0325*8/.35)/(100*8/12*2*math.pi/60); print("  current at the stop: "+", ".join(f"{STOP/e/Kt+.0325:.2f} A (gears {e*100:.0f} %)" for e in (.5, .6, .7))+f"; at stall with 12 V {.35*1.5:.2f} A")
    print(f"  time: {DEEP/PITCH:.1f} turns; at 12 V up to 100 a minute, loaded about 60: {DEEP/PITCH/1.0:.0f} s")
