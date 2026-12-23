"""Prediction for the wheel test, written before the test sheet and before any pull. python predict.py
One printed wheel dragged through dry grains, LOCKED (cannot turn) or ROLLING (turns freely on its axle). Highest pull in the first wheel diameter and the mean after it.
Model: resistive force theory of ../which_ground/pull_check/own_pull.py. It came out 2 to 2.7 times too low for a locked wheel measured by others (22 N at 24.5 N load), so the
locked best value is the middle between the model and 0.9 x load; range from the model alone to 1.3 x load.
A freely rolling wheel makes no thrust: the sand turns it, axle rubbing 0.25 on a 4 mm radius. That is NOT the wheel of the rover, which is DRIVEN; so a third way: TURNED by hand crank."""
import sys, json, math, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, 'docs/next_version/which_ground/pull_check'); import own_pull as O
G = 9.81
def torque(R, w, z, vx, vz, om):
    """turning force of the sand on the wheel per zeta, N m, + = drives it forward (as rolling)"""
    T = O.TH; px, pz = R*np.sin(T), -R*np.cos(T); dep = z-R-pz; a, b = vx+om*pz, vz-om*px; k = (dep > 0) & (a*np.sin(T)-b*np.cos(T) > 0)
    be = np.arctan2(-np.sin(T)*np.sign(np.cos(T)+1e-12), np.abs(np.cos(T))); az, ax = O.stress(be, np.arctan2(-b, a)); q = dep*100*R*(T[1]-T[0])*w*1e4*k     # ax acts against +x, az up
    return float((q*(-ax*pz-az*px)).sum())
def free(D, w, z, load, zeta, fr):
    """a wheel that turns freely: the slip at which the sand's turning force just beats the axle's rubbing fr (N m)"""
    lo, hi = 0., 1.5
    def g(s): om = s*.01/(D/2); p, t = O.pull(D/2, w, z, load, zeta, om); return zeta*torque(D/2, w, z, .01, t*.01, om)-fr
    if g(0) <= 0: return 0.
    for _ in range(12): m = (lo+hi)/2; lo, hi = (m, hi) if g(m) > 0 else (lo, m)
    return lo
def drag(D, w, load, z0, zeta, slip):
    """pull N: start, peak, later mean; slip = rim speed / forward speed (0 locked, 1 rolling, 3 driven)"""
    z = z0; F = []
    for i in range(45):
        om = (free(D, w, z, load, zeta, .25*load*.004) if slip == 'free' else slip)*.01/(D/2); p, t = O.pull(D/2, w, z, load, zeta, om); F.append(p); d = D/30; z = min(max(z-t*d, .001), D)
    return F[0], max(F), float(np.mean(F[30:]))
def cart(D, w, m, pw=None):
    """cart on 4 wheels, all numbers as share of its weight: low / middle / high over the grain strength"""
    L = m*G/4; r = {}
    for nm, z0 in (('sunk to the axles', D/2), ('set down, a quarter wheel deep', D/4)):
        for k, sl in (('blocked', 0), ('free', 'free'), ('driven, rim x3', 3)):
            q = [drag(D, w, L, z0, ze, sl) for ze in (.35, .8, 1.6)]; r[nm, k] = [[round(4*x[i]/(m*G), 2) for x in q] for i in (1, 2)]
    return r
if __name__ == '__main__':
    print('SCALING: grains push with (depth x area), so forces grow with size^3. Same shape, same share of the weight, if the weight goes with size^3 (same grains).')
    M = .37*0+5*(4/12)**3; print(f'  rover 5 kg on 12 cm wheels -> model on 4 cm wheels: {1000*M:.0f} g'); N = 3000 if False else None
    for nm, D, w, m in (('rover 5 kg, 12 x 5.4 cm', .12, .054, 5.), ('model 185 g, 4 x 1.8 cm', .04, .018, .185)):
        print(nm); [print('   %-32s %-16s highest pull / weight, soft-middle-firm grains %s   later mean %s' % (*k, *v)) for k, v in cart(D, w, m).items()]
