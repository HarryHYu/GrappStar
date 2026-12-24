"""Pictures of the first page of DART_ONE_EVENING.pdf: every piece of the plate that was printed (kedge/pack_v37), the steps without words in them, three photos.  python front.py [table steps photos]"""
import sys; from pictures import *; from PIL import Image, ImageChops
PK = HERE+"/../../../kedge/pack_v37/"; BAG = "#dfe3e7"
def rx(m, deg, ax=(1, 0, 0)): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), ax)); return m
def table():
    """every piece of the plate laid out on a table. orange: gets a new shape later, yellow: the same shape again (compared: pack_v37 with pack_v39), grey: not tonight"""
    T_ = lambda n: trimesh.load(f"{PK}coupon/coupon_{n}.stl", force="mesh"); g = lambda *n: [(T_(k), BAG, "") for k in n]
    R = [[(M("frame"), OR, "body"), (M("righting_leg"), OR, "leg"), (M("cover_top"), OR, "top cover, grooved"), (flip("cover_belly"), OR, "belly cover, smooth")],
         [(rx(M("drill_leg_L_auger"), 90), OR, "drill L, one dent"), (M("drill_leg_L"), OR, "arm L"), (rx(M("drill_leg_R_auger"), 90), OR, "drill R, two dents"), (M("drill_leg_R"), OR, "arm R"), (M("deck"), OR, "lower tray"), (M("deck2"), YE, "upper tray")],
         [(rx(M("tail_plate"), -90, (0, 1, 0)), OR, "tail cover"), (M("hatch"), YE, "lid"), (M("leg_carrier"), YE, "holder"), (rx(M("cap_L"), 90), YE, "cap L"), (rx(M("cap_R"), -90), YE, "cap R"), (rx(M("coupler_L"), 90, (0, 0, 1)), YE, ""), (rx(M("coupler_L"), 90, (0, 0, 1)), YE, "<2 round shafts"), *[(M("leg_coupler_L"), YE, "<4 six-sided" if i == 2 else "") for i in range(4)],
          *g("nut_gauge_L", "nut_gauge_R", "insert_wrench", "tray_rack_1", "tray_rack_2", "motor_gauge", "paperclip_former", "line_threader_1", "line_threader_2")]]
    ms, W, y, wide = [], [], 0., 545.
    for r in R:
        w = sum(np.ptp(m.vertices[:, 0]) for m, _, _ in r); gap = (wide-w)/(len(r)-1); x = 0.; d = max(np.ptp(m.vertices[:, 1])+.6*np.ptp(m.vertices[:, 2]) for m, _, _ in r); y -= d
        for m, c, t in r: m = m.copy(); b = m.bounds; m.apply_translation((x-b[0][0], y-b[0][1]+(d-.6*np.ptp(b[:, 2])-np.ptp(b[:, 1]))/2, -b[0][2])); ms.append((m, c)); W.append((t, m)); x += np.ptp(b[:, 0])+gap
        y -= 11
    C, to = view(ms, -90, 58, 2400, 800, 3); f = plt.figure(figsize=(24, 8.4), dpi=100); ax = f.add_axes([0, 0, 1, 1]); ax.imshow(C, extent=(0, 2400, 800, 0)); ax.set_xlim(0, 2400); ax.set_ylim(840, 0); ax.axis("off")
    P_ = lambda m: (lambda q: (min(q[0]), max(q[0]), max(q[1])))(to(m.vertices)); tx = lambda x, y0, t, ha="center": ax.text(x, y0+6, t, fontsize=29, ha=ha, va="top")
    for i, (t, m) in enumerate(W):
        if t: x0, x1, y0 = P_(m); tx(P_(W[i-1][1])[1]/2+x0/2 if t[0] == "<" else (x0+x1)/2, y0, t.strip("<"))
    tx(P_(W[-9][1])[0], max(P_(m)[2] for _, m in W[-9:-4]), "nine small tools: into a bag tonight", "left")
    f.savefig(f"{HERE}/img/f_table.png"); plt.close(f); trim(f"{HERE}/img/f_table.png")
def trim(p, k=6): m = Image.open(p).convert("RGB"); b = ImageChops.difference(m, Image.new("RGB", m.size, "white")).point(lambda v: 255 if v > 12 else 0).getbbox(); m.crop((max(0, b[0]-k), max(0, b[1]-k), min(m.width, b[2]+k), min(m.height, b[3]+k))).quantize(128).save(p, optimize=True)
def save(ms, cam, name, w=760, h=430): C, _ = view(ms, *cam, w, h, 4); p = f"{HERE}/img/{name}.png"; Image.fromarray((np.clip(C, 0, 1)*255).astype(np.uint8)).save(p); trim(p)
def ten():
    S = {n: (ms, cam) for n, ms, cam, _ in steps()}
    for n in (1, 2, 3, 4, 5, 6, 9, 11, 12): save(*S[n], f"f_{n:02d}")
    save(G("frame", *SH)+[(mv("deck", (62, 0, -5)), OR), (mv("deck2", (74, 0, 9)), YE), (mv("hatch", (4, 0, 24)), OR), (arrow((62, 0, 52), (62, 0, 38)), RED), (arrow((250, 24, 6), (225, 24, 6)), RED)], (50, 36), "f_07")
cut = lambda m, x, s: (M(m) if isinstance(m, str) else m).slice_plane((x, 0, 0), (s, 0, 0))
def photos():
    leg = trimesh.intersections.slice_mesh_plane(M("righting_leg"), (-1, 0, 0), (70, 0, 0), cap=True, engine="manifold"); save([(leg, LG), (mv("leg_coupler_L", (0, 3.2, 0)), OR)], (62, 30), "p_1", 700, 420)
    save([(M("frame"), GR), (corner(1), RED)]+[(turn(M(n), 1, 24, [50, 23, 11]), YE) for n in arm("L")], (34, 14), "p_2", 700, 420)
    save([(cut("frame", 92, 1), GR), (cut(mv("cover_top", (4, 0, 0)), 92, 1), OR), (cut("cover_belly", 92, 1), YE)], (38, 30), "p_3", 700, 420)
if __name__ == "__main__":
    w = sys.argv[1:] or ["table", "steps", "photos"]
    if "table" in w: table()
    if "steps" in w: ten()
    if "photos" in w: photos()
