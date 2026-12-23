"""Run in base/ of helper/launcher-fix: their own strength table (physics/backstop.py) for three printing errors."""
import os,sys; os.environ["GRAPPSTAR_BUILD"]="D51"; sys.path[:0]=[os.getcwd(),os.getcwd()+"/cad/parts"]
from tools.params import load_params; P=load_params()
from physics import backstop as K
F0=38.4*3
for e in (0,.1,.2):
    q=sorted(K.rows(P,err=e),key=lambda r:r["sf"])
    print("printed",e,"too thin; weakest at the still load of 115 N:",[(r["where"],r["what"][:40],r["sf"],r["careful"]) for r in q[:3]])
    print("   force where the weakest place reaches its real strength: %.0f N, its careful value %.0f N"%(F0*q[0]["sf"],F0*min(r["careful"] for r in q)))
