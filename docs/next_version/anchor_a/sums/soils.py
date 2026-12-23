"""The five soils. Dry sand: every set of the three numbers that lands near BOTH published tests (fit_sand.py). Other soils: textbook sized, GUESSED:
c and phi from kedge/soil/SOIL_CHECK.md, cohesion factors M from Terzaghi / Prandtl (lid 3, wall 2 sqrt(Kp) x 1.5 to 2.5 for the sides, bearing Nc 15 to 30)."""
from dragsim import Soil
FIT = [(2,4,20),(2,5,16),(2.5,3,25),(2.5,4,20),(3,3,30),(3,3,35),(3,4,25),(3,5,20),(3.5,4,35),(4,3,25),(4,4,30)]   # 11 of the 30 sets that fit_sand.py found
def soils():
    d = {}
    d["dry sand"]   = [Soil("dry sand", 15.5e3, 0, 33, 22, *n) for n in FIT]
    d["damp sand"]  = [Soil("damp sand", 16.5e3, c, 34, 23, *n, 3, m, b) for n in FIT[::3] for c, m, b in ((500, 6, 20), (1200, 7, 25), (2000, 8, 28))]
    d["dug bed"]    = [Soil("dug bed", 12.5e3, c, 28, 19, *n, 3, m, b) for n in ((2,4,12),(2.5,5,15),(3,6,20)) for c, m, b in ((1000, 5, 15), (2000, 6, 18), (3000, 7, 22))]
    d["settled loam"] = [Soil("settled loam", 16e3, c, 30, 20, *n, 3, m, b) for n in ((2,4,15),(3,5,20),(3,6,25)) for c, m, b in ((3000, 6, 18), (5000, 7, 22), (8000, 8, 27))]
    d["firm lawn"]  = [Soil("firm lawn", 16.5e3, c, 32, 21, *n, 3, m, b) for n in ((2,4,20),(3,6,30)) for c, m, b in ((8000, 6, 20), (12000, 7, 25), (18000, 8, 30))]
    return d
