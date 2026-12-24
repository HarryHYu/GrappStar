"""The drawing team's lever formula against the full sum and against Christensen's pulls.  python lever_check.py"""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H+'/../../../../kedge/soil'); from stick import stick
lev = lambda L, e: (math.hypot(L+2*e, L)-(L+2*e))/((math.sqrt(2)-1)*L); s = lambda L, e, c, ph, g, w=.0115: stick(L, w, c, ph, g, 'hansen', e, 80)/stick(L, w, c, ph, g, 'hansen', 0, 80)
print('share of the hold left, line e above the ground: their formula / full sum settled soil (c 6, 30 deg) / dug bed (c 2, 28) / dry sand')
for L in (.1, .08, .06, .04):
    for nm, e in (('ring at the ground, 5 mm', .005), ('neck of the screw', .006+.1-L)): print(f'  {L*1e3:3.0f} mm deep, {nm:26s} {lev(L, e):.2f} / {s(L, e, 6e3, 30, 16e3):.2f} / {s(L, e, 2e3, 28, 12.5e3):.2f} / {s(L, e, 0, 33, 15.5e3):.2f}')
print('Christensen, 250 deep, 225 against 50 mm up: measured 0.67, their formula %.2f, full sum %.2f' % (lev(.25, .225)/lev(.25, .05), s(.25, .225, 0, 42.8, 17e3, .05)/s(.25, .05, 0, 42.8, 17e3, .05)))
print('            500 deep, 225 against 50 mm up: measured %.2f, their formula %.2f, full sum %.2f' % ((59+53.5)/(78.3+73.4), lev(.5, .225)/lev(.5, .05), s(.5, .225, 0, 42.7, 17e3, .05)/s(.5, .05, 0, 42.7, 17e3, .05)))
