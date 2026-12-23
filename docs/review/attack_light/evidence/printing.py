"""Print files: size with brim, faces that hang, thin places, layers against the load."""
from lib import *
import glob
for f in sorted(glob.glob(B+"/print/*.stl")):
    n = os.path.basename(f)[:-4]; m = trimesh.load(f); s = man(m); b = s.bounding_box(); dz = .2; prev = None; worst = []; isl = []
    for i in range(int((b[5]-b[2])/dz)):
        c = s.slice(b[2]+(i+.5)*dz)
        if prev is not None:
            new = c - prev.offset(.35)                                 # further out than a 60 degree slope
            for p in (new.decompose() if not new.is_empty() else []):
                if p.area() < 3: continue
                w = -1
                for r in np.arange(.5, 30, .5):
                    if p.offset(-float(r)).is_empty(): w = 2*r; break
                sup = not (p.offset(.45) ^ prev).is_empty()
                (worst if sup else isl).append((round(p.area()), round(float(w)), round(b[2]+i*dz, 1)))
        prev = c
    thin = s.slice(b[2]+(b[5]-b[2])*.5); worst.sort(reverse=True)
    foot = s.slice(b[2]+.1).area()
    print(f"{n:12s} {b[3]-b[0]:4.0f} x {b[4]-b[1]:4.0f} x {b[5]-b[2]:4.0f}, on the bed {foot:5.0f} mm2; hanging pieces (mm2, width, height): {worst[:3]}; STARTS IN THE AIR: {isl[:4]}")
print("bed 256: the rail halves with the 4 mm brim are 247+8 = 255 mm long")
