"""Tent stake pocket guide (Industrial Fabrics Association, tables for a 25 mm steel stake 915 mm deep) against the high formula.  python cross_check.py"""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H+'/../../../../kedge/soil'); from stick import stick
for c in (5e3, 15e3):
    f = lambda L, e: stick(L, .0254, c, 30, 16.5e3, 'hansen', e, 60); b = lambda L, e: stick(L, .0254, c, 30, 16.5e3, 'broms', e, 60)
    print(f'c {c/1e3:.0f} kPa: depth 610 against 914 mm: guide 0.54, high {f(.61,.051)/f(.914,.051):.2f}, low {b(.61,.051)/b(.914,.051):.2f} | line 254 against 51 mm up: guide 0.92, high {f(.914,.254)/f(.914,.051):.2f}')
