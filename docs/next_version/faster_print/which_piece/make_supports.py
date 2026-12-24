"""rim and support lines of the big dart plate, out of the G-code that ../supports/make.py keeps. Not there? It is sliced first"""
import importlib.util, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "../supports"); sys.path[:0] = [D, os.path.join(H, "../attack")]
s = importlib.util.spec_from_file_location("supports_make", D + "/make.py"); K = importlib.util.module_from_spec(s); s.loader.exec_module(K)
o = os.path.join(K.KEEP, K.MAIN.replace("/", "_"))
if not os.path.exists(o + "/plate_1.gcode"): K.slice_(K.MAIN)
L = K.M.lines(o + "/plate_1.gcode", {int(k): v for k, v in json.load(open(o + "/names.json")).items()})
