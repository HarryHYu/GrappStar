"""Do the student's print files 11a and 11b hold the same shapes as the drawing?   python same.py <unzipped folder with the two .3mf>"""
import sys, glob, re, zipfile, trimesh, numpy as np
from wlib import A
for p in sorted(glob.glob(sys.argv[1]+"/*1[ab]_winch*.3mf")):
    s = trimesh.load(p); names = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]*)"', zipfile.ZipFile(p).read("Metadata/model_settings.config").decode()))
    for k in s.graph.nodes_geometry:
        g = s.graph[k][1]; m = s.geometry[g]; nm = names[str(int(g)+1)]; key = re.sub(r"^(bearing_key)_\d$", r"\1", nm); r = A[key]
        print(f"{nm:20s} closed {m.is_watertight}  volume file {m.volume:9.1f}  drawing {r.volume():9.1f}  surface {m.area:9.1f} {r.surface_area():9.1f}", "SAME" if abs(m.volume-r.volume()) < 2 and abs(m.area-r.surface_area()) < 2 else "DIFFERENT")
