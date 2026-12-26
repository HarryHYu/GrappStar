import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import numpy as np, bpy
import gs_render as Rr, gs_env as E, toon as K
from toon import T, R, S, V, Matrix, Vector
name, out, w, h, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); opt = dict(a.split("=", 1) for a in sys.argv[6:])
import scenes
Rr.clean(); K._m.clear(); s = Rr.setup(w, h, spp, threads=int(opt.get("threads", 4)), exposure=float(opt.get("ev", 0.0)), noise=0.03, look="AgX - Medium High Contrast"); getattr(scenes, name)(opt)
if "ev" in opt: s.view_settings.exposure = float(opt["ev"])
Rr.render(out)
