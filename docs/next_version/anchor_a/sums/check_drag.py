"""Tries values of the three sand numbers against two published dry sand tests and shows what is left over."""
from dragsim import *
# 1. steel model of a ship anchor, 0.63 kg (8.7 t / 24^3), fluke 71 x 90 mm, shank 138 mm, opens to 35 deg, dragged at normal gravity.
#    measured: 35 to 38 t / 24^3 = 25 to 27 N (31 t = 22 N in dense sand). Depth 50 mm (medium), 105 (38 %), 180 (loosest)
ac14 = Anchor("ship anchor model", .0715, .0903, .010, .138, .012, .010, 35, .63, .15, 0, 1.5e-3, .6, 1.0)
# 2. launched plough 250 g: sizes read off the photo (36 cm in all): share 11 cm long, 10 cm wide, 22 deg, rod 6.4 mm. Measured 58 to 90 N
plough = Anchor("launched plough", .11, .10, .004, .30, .0064, .0064, 22, .25, .2, 0, .5e-3, .3, .5)
def sand(Nu, Nh, Nb, g=15.5e3): return Soil("dry sand", g, 0, 33, 22, Nu, Nh, Nb)
if __name__ == "__main__":
    for Nu in (2, 3, 4):
        for Nh in (4, 6, 8, 11):
            for Nb in (12, 20, 35):
                s = sand(Nu, Nh, Nb); a = run(ac14, s, .6, .002); p = run(plough, s, 1.2, .002); q = run(plough, s, 1.2, .002, line0=30)
                print(f"Nu {Nu} Nh {Nh:2} Nb {Nb} | ship model {a[-30:,1].mean():5.1f} N, depth {1000*a[-1,2]:4.0f} mm, shank {a[-1,3]:4.0f}, open {a[-1,4]:3.0f} | plough peak {p[:,1].max():5.1f} end {p[-30:,1].mean():5.1f} N, depth {1000*p[:,2].max():4.0f} | steps not solved {(a[:,7]>.05).mean()*100:3.0f} % {(p[:,7]>.05).mean()*100:3.0f} %", flush=True)
