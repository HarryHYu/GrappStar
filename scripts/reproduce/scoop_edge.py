"""Only the two numbers of the report's section 8 out of docs/next_version/scoop_checked/bite.py and scoop_edge/blunt.py, with their own functions, in seconds instead of ten minutes:
in how many of 100 dry sands does the light scoop only slide, with an edge of 0.5 mm and of 0.32 mm? Both whole programs run with the word more."""
import os, sys  # noqa: E401
from multiprocessing import Pool
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(R, "docs/next_version/scoop_checked"))
from bite import N, slides, var, w  # noqa: E402
if __name__ == "__main__":
    w.one((w.SC["light 104 g"], w.soils("dry sand", 1)[0], w.BASE, False, .01))
    with Pool(2) as p:
        for edge, n in ((.5, N), (.32, 100)):
            print(f"edge {edge} mm, {n} sands: slides in {slides(p, var('light 104 g', edge), w.soils('dry sand', n), 1.)[0]} of 100", flush=True)
