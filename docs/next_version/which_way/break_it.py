"""What the answer becomes if one of the five sentences of BREAK_IT.md is false.  python break_it.py > break_it.txt"""
import numpy as np; from today import today, ends, line
def go(nm, f=None, **kw):
    w = today(push=kw.pop('push', 'hand 0.9'), **kw)
    if f: f(w)
    print(f'  {nm:62s} {line(ends(w)[0])}')
def good(w): w['o_screw3'][:] = 3; w['o_screw10'][:] = 10
def bad(w): w['o_screw3'][:] = 0
print('3 kg rover, of 100: screw / thrown / laid out / no machine'); go('as it is'); go('1 false: the rover presses with 1.5 kg', push='hand')
go('2 false: soil as in a dug bed, the screw goes deep', soil='wet'); go('3 false: the screw passes everywhere', good); go('  (the other way: it passes nowhere)', bad)
go('4 false: turned wheels need under 0.15', drag=(.12, .5), own=(.35, .35)); go('  (the other way: they need as much as blocked ones)', wheels='blocked')
go('5 false: the scoop never holds', skate=1.); go('  (the other way: it always holds, 60 N in the middle)', skate=0., scoop=60.)
