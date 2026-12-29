"""One throw of the light launcher, as in ../system/chain.py, plus: a line that slopes down to the anchor and a drag that is higher for climbing. Rules: RULES.md. CALCULATED FROM GUESSES."""
import os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+"/../target", HERE+"/../why_back"]; import third_set as Z; from target import *; from why_back import roll as ROLL
HERE = os.path.dirname(os.path.abspath(__file__)); N = 40000; HEIGHTS = (.55, .45, .35, .28, .22, .18, .14, .11, .08); climb = {"rolling": lambda e: 1., "climbing": lambda e: np.minimum(1.3+(e-.4)*.5/.6, 1.8), "1.8 everywhere": lambda e: 1.8}
def crowd(c, how="rolling", n=N, seed=1):
    """rovers of set c and who of them needs more than reversing. The drag stays switched on for the next calls"""
    Z.use(c == 3); Z.roll = lambda e: ROLL(e)*climb[how](np.clip(e, 0, None)); w = Z.rovers(n, seed, P) if c == 3 else rovers(n, seed, P, two=c == 2); return w, more(w)


def saved(w, k, h=.18, sits=.6, hold=55., slope=False, behind=0., loss=False, axle=False, rear=False, part=None):
    """of 100 that need more than reversing: saved by the anchor, would tip, middle angle in degrees. behind: metres from the front axle back to the exit, or "half" a wheelbase. axle: tips over the front axle, only for a level line. rear: anchor behind the rover, pulled back in its own track. part: share of the tipping pull that may be used"""
    n = len(w["kg"]); c, s = np.cos(w["b"]), np.sin(w["b"]); L = .3*(w["kg"]/5)**(1/3); R = .06*(w["kg"]/5)**.29; intime = (w["ua"] < P["alarm"]) & ~w["dead"]; d = np.where(intime, .3+(w["d"]-.3)*w["ustop"], w["d"]); S, D, T = chain.ground(w, d); _, Dl, Tl = chain.ground(w, w["d"])
    back = lambda D, T: ~w["dead"] & ((w["k"]*D-T)*c-s <= 0); out = back(Dl, Tl) | back(D, T); W = (w["kg"]+1.)*G; off = S*c+s; need = W*np.maximum(np.where(w["dead"], off, np.minimum(off, (D-T)*c+s)), P["least"])
    if rear: off = S*c-s; need = W*np.maximum(np.where(w["dead"], off, np.minimum(off, (w["k"]*D-T)*c-s)), P["least"])
    reach = P["throw"]*w["ut"][:, 0]-span(P["drag"], w["zd"][:, 0])-P["front"]; throws = (w["ul"][:, 0] < P["line"]) & (reach >= P["way"]) & (w["uw"][:, 0] <= P["whole"]*WHOLE["B2"]); H = np.where(w["us"][:, 0] < np.clip(sits+P["corr"]*w["zp"], .02, .98), hold*np.exp(P["rho"]*w["z1"]+P["new"]*w["z2"][:, 0]), min(P["on_top"], hold))*(1-np.tan(np.maximum(-w["b"] if rear else w["b"], 0))/np.tan(np.radians(35)))
    g = np.maximum(h-d*R, 0); arm = g+.6*d*R; t = np.zeros(n)
    if axle: arm = np.where(w["dead"], arm, np.maximum(h-R, .01))          # turning wheels: the sand pushes through the axle, so the rover tips over the axle
    if slope: b = L/2 if behind == "half" else behind; t = np.arctan((g+.05)/np.maximum(reach+b, .05)); arm = np.maximum(arm*np.cos(t)-b*np.sin(t), .01); x = (need/W-s)/c; f = np.cos(t)-x*np.sin(t); need = np.where(f > .05, need/np.maximum(f, .05), np.inf)
    if loss: a = np.degrees(t); H = H*np.clip(1-a/40, 0, 1)
    tip = W*(.5*L*c+(-.35 if rear else .35)*L*s)/arm*(part or P["tipping"]); free = ~out & throws & (np.minimum(np.minimum(H, 80.), tip) >= need); return 100*free[k].mean(), 100*(~out & (tip < need))[k].mean(), float(np.median(np.degrees(t[k & throws])))
