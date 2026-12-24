"""How much of the 32 of 100 survives if the scoop holds less?  3 kg rover, sum of ../which_way/RULES.md.  python how_much_survives.py > how_much_survives.txt"""
import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../which_way'))
from one_rule import rule
from today import line
for nm,kw in (('as it is, 30 N',{}),('30 % less',dict(scoop=21.)),('30 % less, more scatter .55',dict(scoop=21.,scoop_sd=.55)),('half',dict(scoop=15.)),('30 % more',dict(scoop=39.)),('skates 30 of 100, 30 N',dict(skate=.3)),('skates 30, 21 N',dict(scoop=21.,skate=.3))):
    y,w,e=rule(3,n=200000,**kw); t=(e=='BUILD: thrown scoop')|(e=='scoop holds, may not be thrown: lay it out first'); print(f"{nm:32s}{line(y)} scoop together {y[1]+y[2]:.1f} | truth strong enough {100*w['T_scoop'].mean():.0f}, right when it says scoop {100*w['T_scoop'][t].mean():.0f}")
for s in (30,21):
    for kg in (2,5): y=rule(kg,scoop=float(s))[0]; print(kg,'kg',s,'N',line(y))
import numpy as np
print('\nthe three sums of the hold, each taken as the truth: skates in x of 100, holds y when it digs (104 g, 66 cm).  The sheet pulls the 140 g scoop')
def sums(s104, h104, sd, s140, h140):
    def f(w):
        n = len(w['scoop']); r = np.random.default_rng(77); u = r.random(n); z = r.standard_normal(n); a = np.where(u < s104, 2., h104*np.exp(sd*z)); b = np.where(u < s140, 2., h140*np.exp(sd*z)); w['scoop'][:] = a
        w['o_scoop'][:] = np.median(b[:, None]*np.exp(.3*r.standard_normal((n, 5))), 1)*np.exp(.2*r.standard_normal(n)); w['T_scoop'][:] = np.minimum(a, 30.) >= w['driven']*9.81*3.87; w['o_104'] = np.median(a[:, None]*np.exp(.3*r.standard_normal((n, 5))), 1)*np.exp(.2*r.standard_normal(n))
    return f
S = {'old sum C': (.05, 37, .22, .01, 56), 'old sum A': (.18, 30, .45, 0., 48), 'blind sum, blunt rib (wrong)': (.47, 47, .2, .10, 77), 'blind sum, real rib': (.04, 44, .17, 0., 83)}
for nm, a in S.items():
    for door in ('140 g, door 43 N', '104 g itself, door 25 N'):
        def g(w, a=a, door=door):
            sums(*a)(w)
            if door.startswith('104'): w['o_scoop'][:] = w['o_104']*43/25
        y, w, e = rule(3, n=200000, f=g); t = (e == 'BUILD: thrown scoop')|(e == 'scoop holds, may not be thrown: lay it out first')
        print(f'  {nm:28s} test with {door:24s}{line(y)} | right when it says scoop: {100*w["T_scoop"][t].mean():.0f} of 100')
