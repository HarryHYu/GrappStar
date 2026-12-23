"""All sums of the light launcher.  python sums.py  (only numpy).  Writes numbers.json.  Everything printed is CALCULATED unless a line says otherwise."""
import json, math, os
import numpy as np
from params import *
HERE = os.path.dirname(os.path.abspath(__file__)); N = {}
def head(t): print("\n== "+t)
P = {k: v for k, v in json.load(open(os.path.join(HERE, "masses.json"))).items()}

head("1 Rubber")
A1 = math.pi/4*(TUBE_OD**2-TUBE_ID**2)
f = lambda L: G_LATEX*(L-1/L**2)*A1                          # one strand, N
w = lambda L: G_LATEX/2*(L*L+2/L-3)                          # MJ/m3
# published pulls of the black exercise band (kgf at 25 to 250 %, MEASURED by others): is the shape of the curve right?
kg = np.array([1.27, 2.18, 2.76, 3.28, 3.80, 4.32, 4.74, 5.23, 5.73, 6.33]); lam = 1+np.arange(1, 11)*.25
g_ = lam-1/lam**2; k = (kg*G)@g_/(g_@g_); err = kg*G/(k*g_)-1
print(f"rubber law against 10 measured band pulls: error {err.min()*100:+.0f} to {err.max()*100:+.0f} % (stretch 1.25 to 3.5); stiffness {k/(150*.35):.2f} MPa if the band is 150 x 0.35 mm (size GUESSED)")
L0 = (BAND_HOME+STROKE)/LAM_MAX; lam_h = BAND_HOME/L0
def band_force(x, n=STRANDS): return n*f((BAND_HOME+x)/L0)    # x = mm drawn
def stored(n=STRANDS): return n*A1*L0*1e-3*(w(LAM_MAX)-w(lam_h))
xs = np.linspace(0, STROKE, 2001); num = np.trapezoid([band_force(x) for x in xs], xs)/1000
m_band = STRANDS*A1*(L0+25)*.93e-3
print(f"free length {L0:.1f} mm, stretch {lam_h:.2f} to {LAM_MAX}, pull at home {band_force(0):.0f} N, drawn {band_force(STROKE):.0f} N")
print(f"stored: formula {stored():.2f} J, counted {num:.2f} J; with stiffness 0.28 / 0.42: {stored()*.8:.1f} / {stored()*1.2:.1f} J; rubber {m_band:.1f} g with knots = {stored()/m_band:.1f} J/g")
N.update(stored=stored(), peak=band_force(STROKE), L0=L0, m_band=m_band)

head("2 Shot")
r = R_FULL*1e-3; m_line_kg_m = 0.15e-3                        # 0.5 mm braid, kg per m, GUESSED
J_drum = .5*P["drum"]["grams"]*1e-3*(.0105**2); m_drum = J_drum/r**2
m_sled = P["sled"]["grams"]*1e-3; DRAG = 0.5                  # N, soft brake finger at the line
def stroke(m_a, n=STRANDS, eta=ETA_RUBBER, gl=1.0, dt=2e-5):
    m = m_a+m_sled+m_band*1e-3/3*n/STRANDS+m_drum+m_line_kg_m*LINE_L*.7; x = v = 0.0; th = math.radians(UP_DEG); W = 0
    while x < STROKE/1000:
        F = eta*gl*band_force(STROKE-x*1000, n)-DRAG-(m_a+m_sled)*G*(math.sin(th)+MU_SLIDE*math.cos(th))
        v += F/m*dt; x += v*dt; W += F*v*dt
    return v, W, m
def flight(m_a, v, line=True, wind=0.0, dt=1e-3, cda=0.004):
    th = math.radians(UP_DEG); a0 = math.radians(UP_DEG); L = .35
    h = (PIV_H+(-PIV_Z)*math.cos(a0)+L*1000*math.sin(a0))/1000
    x, z, vx, vz, t, top = L*math.cos(a0), h, v*math.cos(th), v*math.sin(th), 0, h; x0, z0 = 0.0, .1
    while z > 0:
        ux = vx-wind; s = math.hypot(ux, vz); sp = math.hypot(vx, vz); out = math.hypot(x-x0, z-z0)
        T = (DRAG+m_line_kg_m*sp**2+.3*.5*1.2*1.2*LINE_D*1e-3*out*sp**2) if line else 0
        D = .5*1.2*cda*s; m = m_a+(m_line_kg_m*out*.5+m_drum if line else 0)
        ax, az = (-D*ux-T*vx/sp)/m, (-m_a*G-D*vz-T*vz/sp)/m
        vx += ax*dt; vz += az*dt; x += vx*dt; z += vz*dt; t += dt; top = max(top, z)
    return x, t, top
print("distance is from the hinge. No line = the rope is cut or missing")
N["shots"] = {}
for m_a, n, gl in ((.25, 4, 1), (.20, 4, 1), (.15, 4, .75), (.10, 2, 1)):          # .75: thinner tube, 2 x 4 mm
    v, W, m = stroke(m_a, n, gl=gl); R, t, top = flight(m_a, v); R0, _, _ = flight(m_a, v, False)
    N["shots"][f"{int(m_a*1000)}g_{n}"] = dict(v=v, J=.5*m_a*v*v, R=R, R0=R0, t=t, top=top)
    print(f"anchor {m_a*1000:3.0f} g, {n} strands{" of 2 x 4 mm tube" if gl < 1 else ""}: {v:.1f} m/s (energy balance {math.sqrt(2*W/m):.1f}), {.5*m_a*v*v:.1f} J in the anchor, lands at {R:.1f} m (no line {R0:.1f}), {t:.2f} s, top {top:.1f} m")
lo = flight(.25, stroke(.25, 4, .7, .8)[0])[0]; hi = flight(.25, stroke(.25, 4, .85, 1.2)[0])[0]
v1 = stroke(.25)[0]; nf = flight(.25, math.sqrt(2*stored()*1.2/(.25+m_sled)), False)[0]
print(f"250 g: spread {lo:.1f} to {hi:.1f} m if the rubber is 20 % softer or stiffer and gives back 70 to 85 %")
print(f"worst case for the safety zone: stiffest rubber, no losses, no line, 250 g: {nf:.1f} m, {math.sqrt(2*stored()*1.2/(.25+m_sled)):.1f} m/s, {stored()*1.2:.1f} J")
bad = flight(.10, stroke(.10, 4)[0], False); print(f"WRONG USE: 100 g anchor with all 4 strands: {stroke(.10,4)[0]:.1f} m/s, {bad[0]:.1f} m without line")
N.update(R_lo=lo, R_hi=hi, R_worst=nf, v_wrong=stroke(.10, 4)[0], R_wrong=bad[0])
print(f"pull on the line while the drum spins up: {DRAG+m_drum*band_force(STROKE)*ETA_RUBBER/(.25+m_sled+m_drum):.1f} N")

head("3 Winch: 99:1, 25 mm gear motor, 91 g")
print(f"line on the drum: radius {R_EMPTY:.2f} mm empty, {R_FULL:.2f} mm with {LINE_L} m. Gearbox limits {T_SHORT:.2f} N m short, {T_LONG:.2f} N m long")
tab = {}
for F in (40, 50, 60, 80):
    out = []
    for rr in (R_EMPTY, R_FULL):
        T = F*rr/1000/.95; I = I0+(I_STALL-I0)*T/T_STALL; rpm = RPM0*(1-T/T_STALL); out.append((T, rpm*2*math.pi*rr/60/10, I))
    tab[F] = out
    print(f"{F} N: {out[0][0]:.2f} to {out[1][0]:.2f} N m = {out[1][0]/T_SHORT*100:.0f} % of the short limit, {out[1][0]/T_LONG*100:.0f} % of the long limit; {out[0][1]:.1f} to {out[1][1]:.1f} cm/s, {out[0][2]:.1f} to {out[1][2]:.1f} A")
Fd = band_force(STROKE)+5+.25*G; Td = Fd*R_FULL/1000/.95
print(f"drawing the rubber: up to {Fd:.0f} N at the full drum = {Td:.2f} N m = {Td/T_SHORT*100:.0f} % of the short limit, {STROKE/10/tab[80][1][1]:.0f} s")
print(f"largest pull: {T_LONG*.95/R_FULL*1000:.0f} N for long, {T_SHORT*.95/R_FULL*1000:.0f} N for short. Stalled, {T_STALL:.1f} N m would give {T_STALL/R_EMPTY*1000*.95:.0f} N: the driver must cut the current at 1.7 A")
N.update(draw_N=Fd, draw_T=Td, F_long=T_LONG*.95/R_FULL*1000, F_short=T_SHORT*.95/R_FULL*1000, winch80=tab[80][1])

head("4 Masses")
bom = [("Winch motor", M_MOTOR, "maker"), ("Metal hub on the motor shaft", 7, "guess"), ("Two 9 g servos with horns", 20, "maker 9 g + guess"),
       ("Carbon tube 10/8 mm, 0.76 m", .76*45, "maker 45 g/m"), ("Rubber tubes and lifting strap", m_band+5, "sum"), ("Line, 6.5 m", 2, "sum"),
       ("Motor driver, small computer, wires, plugs", 35, "guess"), ("Screws, pins, glue, pen spring", 18, "guess")]
pr = sum(v["grams"]*v["number"] for k, v in P.items() if k != "stirrup_red")
for a, g_a, t in bom: print(f"{a:45s} {g_a:6.1f} g  ({t})")
print(f"{'Printed parts, solid, from the CAD':45s} {pr:6.1f} g")
M = pr+sum(b[1] for b in bom); MR = M*1.25
print(f"SUM {M:.0f} g, with 25 % reserve {MR:.0f} g. Red bar {P['stirrup_red']['grams']} g and anchor {ANCHOR:.0f} g not counted"); N.update(mass=M, mass_reserve=MR, printed=pr, bom=bom)

head("5 Hinge: what lifts the barrel, what lets it fall")
Mb = (M-P["bracket"]["grams"]-10)/1000                       # what swings
items = [(91, 16, -9), (79, 20, 0), (54, 194, 0), (21.4, 347, 0), (20.8, 285, 0), (20, 4, 20), (30, 30, 0), (35, 0, 0)]
cx = sum(a*b for a, b, _ in items)/sum(a for a, _, _ in items); cz = sum(a*c for a, _, c in items)/sum(a for a, _, _ in items)
def rel(x, z, d): t = math.radians(d); X, Z = x-PIV_X, z-PIV_Z; return X*math.cos(t)-Z*math.sin(t), X*math.sin(t)+Z*math.cos(t)
def m_barrel(d, anchor): return Mb*G*rel(cx, cz, d)[0]/1000+(ANCHOR/1000*G*rel(420 if anchor != 'h' else 420, 0, d)[0]/1000 if anchor else 0)
n_s, L_s, post = 4, 85.0, (-140.0, 20.0)                      # strap: strands, free length, hook on the rover (relative to the hinge)
def strap(d):
    hx, hz = rel(39, 24, d); vx, vz = post[0]-hx, post[1]-hz; L = math.hypot(vx, vz); F = n_s*f(L/L_s)
    return F*(hz*(-vx)+hx*vz)/L/1000, F, L/L_s               # nose-up turning force, N m
for d in (0, 20, UP_DEG):
    s = strap(d); print(f"barrel {d:4.0f} deg: strap {s[0]:.2f} N m ({s[1]:.0f} N, stretch {s[2]:.1f}), barrel needs {m_barrel(d, 0):.2f}, with anchor {m_barrel(d, 1):.2f}")
ex = lambda d: strap(d)[0]-m_barrel(d, 0)
arm = lambda d: (rel(360, 0, d)[1])/1000
for T in (2, 5, 10, 20, 40):
    ang = next((d for d in np.arange(UP_DEG, -.01, -.25) if T*arm(d) < ex(d)), None) if T*arm(UP_DEG) > ex(UP_DEG) else UP_DEG
    ang = 0 if ang is None else ang; print(f"level pull {T} N: barrel comes to rest at {ang:.0f} deg, line leaves {PIV_H/10+arm(ang)*100:.0f} cm above the ground")
print(f"lifts an anchor up from flat: {'yes' if strap(0)[0] > m_barrel(0,1) else 'NO'}, reserve {strap(0)[0]/m_barrel(0,1):.2f}")
N.update(strap0=strap(0)[0], need0=m_barrel(0, 1))

head("6 Does the rover tip over its nose?  (30 cm wheel base, weight in the middle, launcher hinge 1 cm ahead of the front edge, edge 5 cm ahead of the front axle)")
WB, FRONT = .30, .05
def tip(m_r, m_l, x_l, h, slope=0.0, wheel_push=0.0):
    """largest level-with-the-slope pull before the rear wheels lift; x_l = launcher's weight ahead of the front axle"""
    s = math.radians(slope); hr = .15
    Mt = G*(m_r*(WB/2*math.cos(s)+hr*math.sin(s))+m_l*(-x_l*math.cos(s)+(.12)*math.sin(s)))
    if h == h_low and Mt/h*(-PIV_Z/1000) < ex(0): return (Mt-ex(0))/(PIV_H/1000)      # barrel not yet flat: the strap keeps the line a little higher
    return Mt/h
xl = FRONT+.041+(cx-PIV_X)/1000*1.0; h_low = (PIV_H-PIV_Z)/1000; N["tip"] = {}
for m_r in (5, 10):
    now = tip(m_r, 6.0, -WB/2, .55); new = tip(m_r, MR/1000, xl, h_low); s20 = tip(m_r, MR/1000, xl, h_low, 20); hi_ = tip(m_r, MR/1000, xl, .33)
    N["tip"][m_r] = dict(now=now, new=new, slope20=s20, stays_up=hi_)
    need = lambda ml: (m_r+ml)*G*(math.sin(math.radians(30))+.2*math.cos(math.radians(30)))
    print(f"{m_r:2d} kg rover: today {now:.0f} N; new {new:.0f} N, uphill 20 deg {s20:.0f} N; if the barrel stays up {hi_:.0f} N. Two thirds of it: {new*2/3:.0f} N. Needed on 30 deg with freely rolling wheels: today {need(6.6):.0f} N, new {need(MR/1000+.25):.0f} N")
    N["tip"][m_r].update(need_now=need(6.6), need_new=need(MR/1000+.25))
p = (.25+m_sled)*v1; print(f"kick of the shot: {p:.2f} N s; a 5 kg rover rolls back at {p*math.cos(math.radians(UP_DEG))/(5+MR/1000):.2f} m/s, free wheels, {(p*math.cos(math.radians(UP_DEG))/(5+MR/1000))**2/(2*G*.05)*1000:.0f} mm at rolling drag 0.05")

head("7 Strength. Allowed: PPA-CF 57 MPa across the layers (maker's sheet as quoted by a search, NOT opened); PETG 45 along / 25 across (GUESSED)")
S = []
def st(name, sig, allow, note): S.append((allow/sig, name, sig, allow)); print(f"{name:62s} {sig:6.1f} of {allow} MPa, factor {allow/sig:4.1f}   {note}")
# a) D shaft straight in plastic
Tm = T_SHORT*1000; hw = math.sqrt(2**2-1.5**2); st("motor's D shaft straight in plastic, 8 mm deep (NOT used)", 3*Tm/(8*hw**2), 60, "so a metal hub is bought")
Wt = .217*(.866*HEX**2)*HEX; tau = Tm/Wt; st("six sided bar of the clutch, twisted, gearbox limit", tau, round(57/1.73,1), "printed standing")
st("same bar, motor stalled (current limit failed)", T_STALL*1000/Wt, round(57/1.73,1), "under 1: it breaks, it is the fuse")
Fc = Tm/4/6.6; st("four claws of the clutch, shear", Fc/(3.4*4.8), round(57/1.73,1), "")
# b) sled at the stop: 2-D frame of the sled, both ends held by the soft rings
Ev = .5*(m_sled+m_band*1e-3/3)*(v1*1.05)**2; Ab = math.pi*(7.0**2-5.2**2); E_T = 100.0;                      # soft plastic in a fast blow, the project's careful value
kb = 2*E_T*Ab/BUMP_T; Fb = math.sqrt(2*Ev*1000*kb)
print(f"sled hits the soft rings with {Ev:.2f} J: {Fb:.0f} N in all, rings squeezed {Fb/kb:.1f} mm of {BUMP_T:.0f}")
def frame(F_mid):
    """bridge 10 x 8 (depth along x) and struts 7 x 5, one half by symmetry not used: whole frame, 5 nodes; returns largest stress"""
    nodes = {0: (5, 0), 1: (5, 28), 2: (5, -28), 3: (12, 4), 4: (50, 26), 5: (12, -4), 6: (50, -26), 7: (12, 0)}
    mem = [(0, 1, 10, 8), (0, 2, 10, 8), (0, 7, 14, 14), (7, 3, 14, 14), (7, 5, 14, 14), (3, 4, 6.5, 5), (5, 6, 6.5, 5), (1, 4, 6, 12), (2, 6, 6, 12)]
    K = np.zeros((24, 24)); data = []; E = 8000.
    for a, b, d, t in mem:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]; L = math.hypot(x2-x1, y2-y1); c, s = (x2-x1)/L, (y2-y1)/L; A, I = d*t, t*d**3/12
        k1, k2, k3, k4 = E*A/L, 12*E*I/L**3, 6*E*I/L**2, 2*E*I/L
        ke = np.array([[k1,0,0,-k1,0,0],[0,k2,k3,0,-k2,k3],[0,k3,2*k4,0,-k3,k4],[-k1,0,0,k1,0,0],[0,-k2,-k3,0,k2,-k3],[0,k3,k4,0,-k3,2*k4]])
        T = np.zeros((6, 6)); T[:3,:3] = T[3:,3:] = [[c, s, 0], [-s, c, 0], [0, 0, 1]]; i = [3*a, 3*a+1, 3*a+2, 3*b, 3*b+1, 3*b+2]
        K[np.ix_(i, i)] += T.T@ke@T; data.append((ke, T, i, d, t, A))
    fixed = [3*4, 3*4+1, 3*6, 3*6+1, 3*1+1, 3*2+1]; free = [i for i in range(24) if i not in fixed]
    Fv = np.zeros(24); Fv[0] = F_mid; u = np.zeros(24); u[free] = np.linalg.solve(K[np.ix_(free, free)], Fv[free]); sm = 0
    for ke, T, i, d, t, A in data:
        q = ke@T@u[i]; sm = max(sm, *(abs(q[j])/A+abs(q[j+2])*6/(t*d*d) for j in (0, 3)))
    return sm
share = 0.5                                                  # half of the sled's mass sits in the middle: cup, bridge, tongue
st("sled, its middle flies on when the ends stop", 1.5*frame(Fb*share), 57, "1.5 x for the sudden blow; layers lie flat")
# c) hook and catch
Fs = band_force(STROKE); st("sled's catch bar, bent by the hook", Fs*11.2/8/(5.2*4**2/6), 57, "")
st("hook lever at its nose, bent", Fs*3.0/(10*4.7**2/6), 57, "")
st("sear pin, M3 steel, two sided shear", Fs/2/(math.pi/4*2.4**2), 200, "")
tail = MU_SLIDE*Fs*14/41; print(f"trigger servo: {tail:.1f} N at the lever's tail x 12 mm = {tail*12/98.1:.2f} kg cm; a 9 g servo has about 1.3 to 1.8 kg cm")
# d) flat stop: line pulls down at 20 degrees near the anchor
for ang, F in ((20, 80), (20, 30)):
    Fst = F*math.sin(math.radians(ang))*.356/.035; Mz = Fst/2*35; z1 = (4.5-(-13))
    st(f"foot, ears at the flat stop, {F} N pulled {ang} deg down", Mz/(6*(16+7)**2/6*(1-(10.2/23)**3)), 25, f"{Fst:.0f} N at the stop, 35 mm out")
T_side = 40*math.sin(math.radians(30))*.36; st("carbon tubes' glue in the breech, 40 N pulled 30 deg sideways", T_side*1000/60/(math.pi*10*22), 3, "epoxy on PETG 3 MPa GUESSED")
st("glue of the muzzle, sled's blow", Fb/2/(math.pi*10*17), 3, "must be glued, roughened, plus one cross pin")
st("pawl, 80 N on the line", 80*R_FULL/12.3/(3.5*3.6), 57, "")
st("line 0.5 mm, 80 N, against 290 N (65 lb class)", 80, 290, "N, not MPa")
N["strength"] = [(round(a, 1), b, round(c, 1), d) for a, b, c, d in sorted(S)]
head("8 Ways to store about 10 J, the thrower only (no winch, no motor, no electronics)")
g = lambda k: P[k]["grams"]
own = .632*45+g("muzzle")+g("sled")+m_band+g("sear")+10+2*g("bumper")+.4*g("breech"); print(f"rubber, this design: rubber {m_band:.1f} g, whole thrower {own:.0f} g")
spr = 4.93; ms = 53.0; print(f"steel pull springs the builder owns: {spr/ms:.2f} J/g; two of them {2*spr:.1f} J, {2*ms:.0f} g, barrel 13 cm longer: {own-m_band+2*ms+12+14:.0f} g (planb.py)")
tau, Gs = 700., 79300.; print(f"best a steel coil spring can do at {tau:.0f} MPa: {tau**2/(4*Gs)/7.85e-3/1000:.2f} J/g = {9.4/(tau**2/(4*Gs)/7.85e-3/1000):.0f} g for 9.4 J, plus a tube and a guide rod")
sb, Eb = 400., 40000.; e = sb**2/(2*Eb)/3; print(f"glass fibre bow at {sb:.0f} MPa: {e/1.9e-3/1000:.2f} J/g if every place works equally hard, about half of that in a simple limb: {9.4/(e/1.9e-3/1000)*2:.0f} g of limbs")
Jw = 2*.5*.050*.03**2; om = 2*8.0/.03*1.0/2; E0 = .5*.25*49/.4; print(f"two flywheels of 50 g, 60 mm: need {E0:.0f} J given off at 40 % grip; at 12000 turns a minute they hold {.5*Jw*(1257)**2:.0f} J")
for m_r in (5, 10): print(f"folding pole 4 m, 140 g: 250 g at the tip turns with {(.25*4.2+.14*1.8)*G:.1f} N m, 100 g with {(.10*4.2+.14*1.8)*G:.1f}; a {m_r} kg rover resists {m_r*G*.15:.1f} N m")
N["thrower"] = own
json.dump(N, open(os.path.join(HERE, "numbers.json"), "w"), indent=1, default=float)
