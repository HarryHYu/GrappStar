"""legfe37.py with a faster solver (pypardiso), else unchanged.   python fast.py OUT RES [json]   from the folder kedge"""
import runpy, sys, pypardiso, scipy.sparse.linalg as spl
spl.spsolve = lambda A, b: pypardiso.spsolve(A.tocsr(), b)
def cg(A, b, **k): return pypardiso.spsolve(A.tocsr(), b), 0
spl.cg = cg; sys.argv = ["legfe37.py"]+sys.argv[1:]; runpy.run_path("legfe37.py", run_name="__main__")
