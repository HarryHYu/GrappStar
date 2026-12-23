"""Hand sums: strength, winch, tipping, throw.  Everything CALCULATED from the drawing; loads and allowed stresses marked G are GUESSED.  python sums.py
Allowed for solid PLA (G): 25 MPa across the layers, 40 MPa along them."""
import math, os
DR = float(os.environ.get('STROKE', 163))                      # draw in mm
F_SP = 4+.114*(DR+23.8); PULL = 30.; ACROSS, ALONG = 25., 40.; R = []
def bend(M, b, h): return 6*M/(b*h*h)                          # N mm, b wide, h in the direction of bending
def st(name, s, ok): R.append((ok/s, name, s, ok))
work = 1e-3*(4*DR+.114*(((DR+23.8)**2-23.8**2)/2)); print(f"spring at full draw {F_SP:.0f} N, work of the draw {work:.2f} J")
# throw: point masses, third of the spring moves along
for g, s in ((69, .60), (104, .70)):
    for sled in (57.,):
        m = (g+sled+53/3)/1000; v = math.sqrt(2*work*.85/m); print(f"scoop {g} g: {v:.1f} m/s, {g/2000*v*v:.1f} J; the sled then brings {(sled+53/3)/2000*v*v:.1f} J into the rings (15 % lost, G)")
v1 = math.sqrt(2*work*.85/(.069+.057+.0177)); Es = (57+53/3)/2000*v1**2; Fs = 2*Es/.011; print(f"sled at {v1:.1f} m/s: {Es:.1f} J, rings give 11 mm (G): peak {Fs:.0f} N, half on each side")
# hook: one alone carries everything
st("hook: nose", bend(F_SP*2, 8.3, 4.9), ALONG); st("hook: bar beside the pin", bend(F_SP*4, 8.3, 6.7)+F_SP/(8.3*6.7), ALONG)
st("hook: printed pin, 5.6 mm, one hook alone", F_SP*10/4/(math.pi*5.6**3/32*.8), ALONG)
st("sled: strip behind the hook's window", bend(F_SP*9.2/8, 3.5, 5), ACROSS); st("sled: tab with the spring's hook", bend(F_SP*14, 5, 20), ACROSS)
st("spring pin, printed standing", F_SP*29/4/(math.pi*10**3/32*.8), ACROSS)
# blow of the sled
Fw = 1000.                                                                         # the bad case: stiff rings that give only 5 mm (attack team, G)
for t, f in (("", Fs), (" at 1000 N", Fw)):
    st("rear foot: step, pressed"+t, f/(22.4*4.2), ALONG); st("rear foot: step, bends"+t, bend(f*2.1, 22.4, 9), ACROSS); st("rear foot: post behind the step"+t, bend(f*math.cos(math.radians(27))*33, 22.4, 23), ACROSS)
    st("joint of the rail: two keys, pressed"+t, f/2/(2.8*8.4), ALONG); st("ear of the rail under a ring"+t, bend(f/2*13, 18, 10), ALONG)
st("same joint, 50 N hand in the middle of the rail (screws)", 50*430/4/16/2/(3*3), ALONG)
v0 = math.sqrt(2*work*.85/.0747); print(f"let go WITHOUT scoop: {v0:.1f} m/s, {work*.85:.1f} J, ring peak {2*work*.85/.011:.0f} N, ears {bend(work*.85/.011*13, 18, 10):.0f} MPa: never")
# pusher: throws the scoop
a = F_SP/((104+57+17.7)/1000); Fp = .104*a; st("pusher under 104 g scoop", bend(Fp*22, 18, 20), ALONG); print(f"start: {a/9.81:.0f} g, the pusher presses {Fp:.0f} N on the scoop")
# winch, line at the full drum
rr = lambda n: 8+.5+(n-1)*.87; L = 0; lay = 0
while L < 4500: lay += 1; L += 2*math.pi*rr(lay)*18
r = rr(lay); T = PULL*r/1000; print(f"4.5 m of 1 mm line: {lay} layers, outer {r:.1f} mm; 30 N need {T:.2f} N m = {PULL*r/34:.0f} N on the crank; motor gears 0.49 N m = {.49/r*1000:.0f} N full, {.49/8.5*1000:.0f} N empty")
st("winch: tongue on the deck, 40 N", bend(40*40, 32, 6), ALONG); print(f"   its three screws together {40*40/18:.0f} N pulling out of the deck (insert in PLA: over 300 N each, G)")
st("pawl", 40*r/16.5/(5*5)+bend(40*r/16.5*3, 5, 7), ALONG); st("ratchet tooth", 40*r/16.5/(5*7)+bend(40*r/16.5*2, 5, 7), ALONG)
st("six sided end of the drum, crank with 30 N", 1.7*30*34/(math.pi*(11.8/2)**3/2), ACROSS*.6); st("crank handle, 30 N at its end", bend(30*26, 12, 12)*1.7, ACROSS)
for f, n, s, ok in sorted(R): print(f"  factor {f:5.1f}  {n}: {s:.1f} of {ok:.0f} MPa")
# tipping forward over the front axle: weight 15 cm behind it, line leaves 17 cm in front of it (5 + 12 cm) (all G)
for hd in (8, 12, 16):
    print(f"deck top {hd} cm above the sand, line at {hd+3.7:.0f} cm. Tips at:")
    for m in (3., 5.):
        print(f"  {m:.0f} kg:", ", ".join(f"line {d} deg down {m*9.81*.15/((hd+3.7)/100*math.cos(math.radians(d))+.17*math.sin(math.radians(d))):.0f} N" for d in (0, 10, 20, 30)))
cord = .7e-3*3*9.81; print(f"hook, unloaded: own weight closes it with 0.34 N mm (attack team), 3 m of cord opens it with {cord*33.5:.1f} N mm, a rubber band of only 0.5 N closes it with {.5*18:.0f} N mm, one of 2 N with {2*18}")
