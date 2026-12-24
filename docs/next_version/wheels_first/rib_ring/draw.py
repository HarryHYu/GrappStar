"""python draw.py   every ring from two sides on its wheel, how to screw it on, how to measure a wheel. Uses the depth picture of the test cart."""
import importlib.util
from rib_ring import *
sys.path.insert(0, HERE+"/../../test_cart"); sp = importlib.util.spec_from_file_location("cp", HERE+"/../../test_cart/pictures.py"); cp = importlib.util.module_from_spec(sp); sp.loader.exec_module(cp); plt, C = cp.plt, sys.modules["cart"]
cp.COL.update(a="#e08a2c", b="#f2c14e", c="#c86a3a", wheel="#7d858e", screw="#111111")
def up(m): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0])); return m      # axle level, joint 0 on top
def body(tag, s):
    if tag == "cart": m = C.wheel(); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0])); m.apply_translation((0, 0, 14+s.lip+.3)); return m
    m = trimesh.creation.annulus(s.r*.25/2, s.r-.05, s.b, sections=128); m.apply_translation((0, 0, s.lip+.3+s.b/2)); return m
def ring(s, out=0.):
    o = []
    for i, m in enumerate(s.all()):
        a = math.radians(360/s.parts*(i+.5)); m.apply_translation((out*math.sin(a), out*math.cos(a), 0)); o.append(("abc"[i], up(m)))
    return o
def screws(s, back=0.):
    o = []
    for i in range(s.parts):
        for z in s.zs: q = s.screw(z); q.apply_translation((back, 0, 0)); o.append(("screw", up(spin(q, -360/s.parts*i))))
    return o
if __name__ == "__main__":
    f, ax = plt.subplots(2, 4, figsize=(16, 8.2)); T_ = dict(cart="our test cart, 9.5 x 1.4 cm", small="small, 6.5 x 2.6 cm, soft", middle="middle, 10 x 4 cm, hard", big="big, 15 x 5 cm, soft")
    for j, (tag, s, _) in enumerate(SIZES):
        for i, (az, el) in enumerate(((-60, 22), (60, 22))): im, _ = cp.view([("wheel", up(body(tag, s)))]+ring(s)+screws(s), az, el, 700/s.D); ax[i, j].imshow(im); ax[i, j].axis("off")
        ax[0, j].set_title(T_[tag], fontsize=15)
    f.text(.012, .7, "outside", rotation=90, fontsize=15, va="center"); f.text(.012, .27, "side to the rover", rotation=90, fontsize=15, va="center"); f.tight_layout(rect=(.02, 0, 1, 1)); f.savefig(HERE+"/img/rings.png", dpi=110); plt.close(f)
    s = SIZES[2][1]; w = ("wheel", up(body("middle", s))); f, ax = plt.subplots(1, 3, figsize=(16, 6.4))
    for a, ms, t in zip(ax, ([w]+ring(s, 16), [w]+ring(s)+screws(s, 26), [w]+ring(s)+screws(s)), ("1  Both halves round the wheel.\nThe lips go over its edges", "2  Screws into the open pockets,\nthin tool along the groove", "3  Turn by turn, all screws.\nA small gap stays: good")): im, to = cp.view(ms, -72, 35, 6.); a.imshow(im); a.axis("off"); a.set_title(t, fontsize=16)
    f.subplots_adjust(0, 0, 1, .86, .01); f.savefig(HERE+"/img/steps.png", dpi=100)
