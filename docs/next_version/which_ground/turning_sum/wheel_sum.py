"""One small wheel that turns in dry sand while it is pulled along: how much does it push (+) or hold back (-)?   Stresses under the wheel after Wong and Reece (1967).
pressure under the rim   p = (kc/b + kphi) z^n * SMALL * SOFT, highest at the angle (0.4 + 0.2 slip) x front angle. Behind the lowest point the sand springs and flows back to KAPPA = half the depth
                         (0.5 is the table value of the laboratory with the 11.6 cm wheel; another one saw 0.5 to 0.95 at small smooth wheels)
rubbing of the sand      t = (c + p tan phi) (1 - exp(-|j|/K)), j = how far the rim has rubbed over the sand (Janosi and Hanamoto)
SMALL = (wheel height / 0.5 m)^0.39: small wheels sink more than plates say. Form and 0.39 (dry sand) published by Meirion-Griffith and Spenko, 0.5 m = the size below which they say the old law fails. That we join the two like this is OUR step.
Sinking grows with slip: extra depth = 1.8 x slip x depth up to slip 0.33, then levels off at about 0.9 x depth (Lyasko 2009, levelled off by a rover group, ASME 2022). SOFT is what makes the sand carry the load at that depth.
slip > 0: the rim runs faster than the wheel moves, 1 - v/(w r).  slip < 0: slower, -(1 - w r/v).  Ribs: sand is rubbed at radius r + 0.7 x rib height (Ding and others: 0.65 to 0.75)."""
import math, numpy as np
KAPPA = .5
def ratio(s): return 1-s if s >= 0 else 1/(1+max(s, -.999))                  # forward speed / rim speed
def forces(z, r, b, s, soil, soft=1., small=True, k=80):
    """push N, lift N, turning moment N m at depth z of the lowest point"""
    kc, kphi, n, c, phi, K = soil; tf = math.acos(max(-1., 1-z/r)); tm = min(.95, .4+.2*abs(s))*tf; tr = -math.acos(max(-1., 1-KAPPA*z/r)); t = tr+(np.arange(k)+.5)*(tf-tr)/k
    te = np.where(t > tm, t, tf-(t-tr)/(tm-tr)*(tf-tm)); kk = (kc/b+kphi)*((2*r/.5)**.39 if small else 1.)*soft
    p = kk*np.maximum(r*(np.cos(te)-math.cos(tf)), 0)**n; j = r*((tf-t)-ratio(s)*(math.sin(tf)-np.sin(t)))
    q = (c+p*math.tan(math.radians(phi)))*(1-np.exp(-np.abs(j)/K))*np.sign(j); d = r*b*(tf-tr)/k
    return float(((q*np.cos(t)-p*np.sin(t))*d).sum()), float(((p*np.cos(t)+q*np.sin(t))*d).sum()), float((q*d*r).sum())
def bis(f, a, b, n=60):
    for _ in range(n):
        m = (a+b)/2
        if f(m) < 0: a = m
        else: b = m
    return (a+b)/2
def extra(s):
    s = abs(s); return 1.8*s if s <= .33 else .5*1.8/(1+math.exp(-8*(s-.25)))
def wheel(W, r, b, s, soil, rib=0., corrected=True):
    """load W (N) on the wheel -> share of the load that it pushes, depth (m), moment / (W r)"""
    if rib: R = r+.7*rib; v = ratio(s)*r/R; s = 1-v if v <= 1 else 1/v-1; r = R
    top = 1.9*r; z0 = bis(lambda z: forces(z, r, b, 0. if corrected else s, soil, 1., corrected)[1]-W, 1e-6, top)
    if not corrected: F, L, M = forces(z0, r, b, s, soil, 1., False); return F/W, z0, M/W/r
    z = min(z0*(1+extra(s)), .98*r); so = bis(lambda x: forces(z, r, b, s, soil, x)[1]-W, 1e-4, 3.); F, L, M = forces(z, r, b, s, soil, so); return F/W, z, M/W/r
