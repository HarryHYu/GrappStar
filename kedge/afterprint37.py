"""The pages for the moment the big dart plate comes off the printer (KEDGE_v37_after_the_print.pdf): what to clean, five measurements, a dry fit,
what to file when something is tight. The places with support are drawn as orange blocks: a box minus the part, so they are where the hole really is.
.venv/bin/python afterprint37.py OUT PACK"""
import sys, os, json, math, shutil
import numpy as np, trimesh, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
OUT, PK = sys.argv[1], sys.argv[2]
IMG = os.path.join(OUT, "review", "after"); os.makedirs(IMG, exist_ok=True)
PJ = {p["name"]: p for p in json.load(open(f"{OUT}/parts.json"))["parts"]}
OR, RED, GREY = "#ef7d1a", "#d0021b", "#aab2bb"
def M(n, own=False):
    p = PJ[n]; d = np.load(f"{OUT}/{n}.npz"); q = PJ[p["parent"]] if p.get("parent") else p
    return trimesh.Trimesh(np.asarray(d["v"], float) + (0 if own else np.array(q.get("pos") or (0, 0, 0))), d["f"], process=False)
def man(m): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
def tri(a): a = a.to_mesh(); return trimesh.Trimesh(np.asarray(a.vert_properties)[:, :3], np.asarray(a.tri_verts), process=False)
def vf(m): return (np.asarray(m.vertices, float), np.asarray(m.faces))
def box(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def rod(x, y, z0, z1, r): return m3.Manifold.cylinder(z1 - z0, r, r, 40).translate((x, y, z0))
def mv(m, d): m = m.copy(); m.apply_translation(d); return m
def pic(tag, ms, at, dist, az, el, marks, w=1100, h=700, size=30):
    fn = f"{IMG}/{tag}.jpg"; v = K.view(fn, at, dist, az, el, w=w, h=h, shadow=0); K.shots(ms, [v]); K.label_view(v, marks, size=size); print(tag, flush=True); return K.trim(fn)
FR = man(M("frame"))
def free(b, most=True):
    """The empty space of the part inside the box; most: only its largest piece."""
    q = (b - FR).decompose(); return max(q, key=lambda s: s.volume()) if most else m3.Manifold.compose(q)
FLIP = np.diag([1.0, -1.0, -1.0, 1.0])                                  # belly up, as it lies on the table
def fl(m): m = m.copy(); m.apply_transform(FLIP); return m
def G(*q): return [(f"g{i}", vf(m), c) for i, (m, c) in enumerate(q)]
frame = M("frame")
well = tri(free(box(26.2, 40.0, -9.4, 9.4, -16.5, 19.0)))
slots = tri(free(box(28.0, 38.5, -11.4, 11.4, -12.0, -1.0)))
ins = tri(rod(23, 0, -19.4, -13.0, 1.95))
lipb = [tri(free(box(21.5, 146.0, *sorted((s * 9.4, s * 11.6)), -16.9, -15.75))) for s in (1, -1)]
lipt = [tri(free(box(69.5, 150.0, *sorted((s * 9.3, s * 11.1)), 13.3, 14.55))) for s in (1, -1)]
tail = [tri(free(box(148.5, 156.0, *sorted((s * 0.7, s * 7.5)), -16.2, -4.5))) for s in (1, -1)]
def corner(s, d=3.0, L=7.0, x0=146.0):
    """What the file takes off one rear corner of the body: d at its front edge, nothing L further back. Without it the drill's thread catches there in 9 of 18 turns (drillturn37.py)."""
    p = [[x0 - 6, 21.0 - d], [x0, 21.0 - d], [x0 + L, 21.0], [x0 + L, 24], [x0 - 6, 24]]
    return FR ^ m3.Manifold.extrude(m3.CrossSection([p if s > 0 else [[a, -b] for a, b in p][::-1]]), 13).translate((0, 0, -4))
def pics():
    P = {}
    P["names"] = f"{IMG}/names.jpg"; shutil.copy(f"{PK}/pictures/3_dart_test_build_PLA.jpg", P["names"])
    P["corner"] = pic("corner", G((frame, GREY), (mv(tri(corner(1)), (-0.15, 0.25, 0.15)), OR)), (138, 12, 1), 95, 112, 26, [("3 mm off here, the edge toward the nose", (760, 50), (146.0, 20.6, 4.0)), ("nothing off here, 7 mm further back", (330, 640), (153.2, 21.0, 0.0))], h=700)
    P["belly"] = pic("belly", G((fl(frame), GREY), *[(fl(q), OR) for q in [well, ins] + lipb]), (78, 0, 0), 330, 238, 42,
                     [("deep square hole", (330, 60), (33, 0, 14)), ("small round hole", (130, 640), (23, 0, 19)), ("two long lips", (760, 90), (95, -10.5, 16.5))])
    P["top"] = pic("top", G((frame, GREY), *[(q, OR) for q in lipt]), (95, 0, 6), 330, 58, 40, [("underneath the two long lips", (330, 60), (105, -10.4, 14.5))])
    P["tail"] = pic("tail", G((frame, GREY), *[(q, OR) for q in tail]), (150, 0, -3), 165, 24, 10, [("two square holes", (820, 520), (156, 4, -10))], h=600)
    # the drill, seen into its open thick end; the arm, seen into its tube; both along their own axis
    au, arm = M("drill_leg_L_auger"), M("drill_leg_L")
    ax = np.array([60.0, 23.0, 11.0]); x0 = au.bounds[0][0]
    bore = man(M("drill_leg_L_auger")); hol = lambda a, b, r: tri(max((m3.Manifold.cylinder(b - a, r, r, 60).rotate((0, 90, 0)).translate((a, 23.0, 11.0)) - bore).decompose(), key=lambda q: q.volume()))
    P["drill"] = pic("drill", G((au, GREY), (hol(x0 + 1.0, x0 + 3.0, 9.2), OR)), (75, 23, 11), 105, 212, 18, [("groove for the paperclip", (640, 60), (x0 + 1.5, 23.5, 19.0)), ("pull out all sticks, 27 mm deep", (560, 650), (x0 + 0.5, 21.0, 8.0))], h=700)
    P["arm"] = pic("arm", G((arm, GREY)), (64, 23, 8), 95, 32, 20, [("flat side inside the tube", (330, 60), (76, 23, 17.0)), ("groove outside", (900, 90), (59.3, 27.0, 17.0))], h=700)
    leg, cp = M("righting_leg"), M("leg_coupler_L")
    P["leg"] = pic("leg", G((leg, GREY), (mv(cp, (0, 16, 0)), OR)), (45, 8, 14), 110, 62, 30, [("small six-sided piece", (760, 650), (33, 25, 14)), ("its hole in the leg", (420, 60), (33, 11.5, 15.5))], h=700)
    ct, cb = M("cover_top"), M("cover_belly")
    brim = lambda m: tri(man(m).trim_by_plane((1, 0, 0), 151.9))
    P["covers"] = pic("covers", G((mv(ct, (0, 0, 8)), "#dceaf5"), (mv(cb, (0, 0, -8)), "#dceaf5"), (mv(brim(ct), (0.05, 0, 8)), OR), (mv(brim(cb), (0.05, 0, -8)), OR)), (100, 0, 0), 330, 40, 14, [("cut the thin rim (brim) off flush here", (420, 60), (154, 6, 27))], h=600)
    return P
if __name__ == "__main__":
    P = pics()
    bl = [
     ("p", "This sheet is for the big plate with all the hard plastic parts of the dart. First clean, then try every joint once, then build with the sheet \"The dart: how it goes together\" (KEDGE_v37_build_in_pictures)."),
     ("p", "You need pliers, tweezers, a sharp knife, a fine flat file, a small flat screwdriver, a caliper, a torch and a pen. **Wear glasses when you pull supports.**"),
     ("h", "1  Off the bed"),
     ("img", P["names"], 138, "What is what on the plate, seen from the front of the printer. The six-sided pieces are all the same, two are spares."),
     ("b", ["Take a photo of the whole plate first.", "**While everything still lies in its place, write L or R with a pen** on the two drills, the two drill arms and the two hinge caps. In the picture above: left drill and left drill arm L, right drill and right drill arm R. The caps: look at the picture \"Left or right?\" on page 2 of the building sheet. Parts already off the plate? That picture shows the drills and arms too.",
            "Did a tall cover fall over? The other parts are probably still good, print only that cover again.",
            "Let the bed get cold. Hold tall parts **at the foot**, never at the top: the drills stand on a wall of only 0.6 mm."]),
     ("h", "2  Clean, in this order"),
     ("p", "From here on **orange in the pictures is where support plastic sits** (or the part the text talks about)."),
     ("p", "**The body (the frame), belly up.** The deep square hole near the nose: pull out everything, 38 mm deep, also from the two narrow slots in its sides. The small round hole in front of it is probably filled with support: pick it empty, "
           "almost 7 mm deep. A brass insert goes in there later. Then scrape the two long lips smooth and clear the channel under them, mostly the first 25 mm at the nose."),
     ("img", P["belly"], 120, "The body, belly up. The nose end is on the left."),
     ("p", "**The body, the other way up.** Two more lips run along the top. Scrape their undersides smooth over the whole length: the trays and the top cover slide there. At the tail empty the two square holes."),
     ("imgs", [(P["top"], "Right way up: underneath the lips, both sides."), (P["tail"], "The tail: two square holes.")], 174),
     ("p", "**Both covers:** cut the thin rim (brim) off flush, all round. This end has almost no spare room. **Leg:** its wide ends are only 2 mm thick, snap supports off sideways."),
     ("imgs", [(P["covers"], "The ends that stood on the bed. Top cover above, belly cover below."), (P["leg"], "The leg and one small six-sided piece (you need two).")], 174),
     ("p", "**Both drills:** pull the small sticks out of the open thick end. Some stand in the groove where the paperclip runs, one goes 27 mm deep, up to a flat ring. The ring must be clean. "
           "**Both arms:** scrape the flat side with support marks inside the round tube. Clean the outside of the tube and its groove."),
     ("imgs", [(P["drill"], "A drill, seen into its thick end."), (P["arm"], "An arm, seen into its tube.")], 174),
     ("p", "**File the two rear corners of the body.** When an arm swings out, the thread of its drill can catch there. Make a slope with the flat file: 3 mm off at the edge toward the nose, nothing any more 7 mm further back. "
           "**Check with the caliper** across both corners, at the edge toward the nose: about 42 mm before, about 36 mm when both are done. The real test comes with the arms on (step 15 of the building sheet)."),
     ("img", P["corner"], 106, "The tail of the body, right way up, its left side. Orange is what the file takes off. The other side is the same."),
     ("h", "3  Measure five things"),
     ("t", [["What", "Should be (mm)", "Yours"], ["Small six-sided piece, from flat side to flat side", "5.50", ""], ["Thick round shaft, across the round part", "9.00", ""], ["Top cover (the one with the long groove), width at the end that stood on the bed", "26.20", ""],
            ["Lower tray, width", "22.00", ""], ["Body, between the two long walls", "22.30", ""]], [110, 34, 30]),
     ("h", "4  Try it dry, one joint at a time"),
     ("p", "No motors, no brass, no screws. Push with your thumbs only. If a part stops, take it out, look for the shiny spot and file there. **After each try take the part out again.**"),
     ("n", ["Both trays, from the tail, the small corner marks up. The lower tray is the one with the broad tongue at the front. The upper one jams at the very end: that is right, it is a wedge. (To get it out, push its front edge back with a small screwdriver.)",
            "The belly cover, then the top cover, from the tail. The end that stood on the bed stays at the tail.", "The leg motor holder up into the deep square hole, its foot toward the nose.",
            "The lid: down into the top, then 4 mm forward, the two thin tongues to the nose.", "A round shaft into the body from each side, the end with the small hole first. Leave about 15 mm outside, nothing stops it yet. Now an arm on it, flat side on flat side.", "The hinge caps, without the arm: do the two round feet go into the two pockets?",
            "A small six-sided piece into the leg. **Expect this one to be too tight.**", "Each drill on its arm, left on left, right on right. It must turn easily."]),
     ("p", "**Everything goes?** Then on to the building sheet, first build, step 0: there the five brass inserts are melted in, with pictures of where and how deep. First build needs only plastic: no motors, no wires."),
     ("pb",),
     ("h", "5  Too tight or too loose?"),
     ("p", "Take off a little, measure, try again. \"Write it down\" means: put it in the chat, with a photo."),
     ("t", [["Where", "Too tight", "Too loose"],
            ["Top cover stops 4 mm before the end", "File both side edges of its last 4 mm, 0.1 each", "Fine, the tail cover holds it"],
            ["A cover is stiff all the way", "Scrape the body's lips again, not the cover", "Up to 0.4 is right"],
            ["Belly cover scrapes in the middle", "Scrape the body's bottom strip, cut the brim off its edges", "Fine"],
            ["Lower tray", "File both long edges, 0.1 each", "It rattles until the two soft battery clamps are in"],
            ["Upper tray", "Scrape the lips above it. Jamming only at the very end is right", "Write it down"],
            ["Leg motor holder", "Look for support in the hole, then file its sides", "Its screw holds it"],
            ["Right-angle motor (second build)", "Metal tabs cut and folded? Then clean the pocket. Never press on the motor", "Up to 0.3 is right"],
            ["Drill motor into the arm (second build)", "Scrape the flat side inside the tube", "Write it down"],
            ["Arm on the round shaft", "File the shaft along its length, the flat too", "Write it down"],
            ["Round shaft on the motor (second build)", "Push both sides at once. Scrape the round side of the hole with a knife tip. No drill bit: it cuts away the flat that turns the shaft", "Write it down, this one matters"],
            ["Six-sided piece into the leg", "Scrape the hole, then two light strokes on each of the six sides. Stop as soon as a firm thumb push works. Never hammer, the leg can split", "Measure how far the leg's end wobbles"],
            ["Hinge cap", "File its two round feet, not the pockets", "Fine, the screw clamps it"], ["Drill on its arm", "Sand the tube where the support was", "Up to 0.4 is right"],
            ["Paperclip", "Clean the groove, file the tip round, no jumbo clips", "Pull the drill: it must stay on"]], [44, 82, 48]),
     ("p", "**Easy to break:** the lid's two thin tongues, the thin tongues at the ends of the trays (never pull a tray by them), the points of the drills, the long lips (scrape along them, do not lever). Pull on the rope with 4 kg at most. If something snaps, keep the piece and photograph the broken face."),
     ("h", "6  Send back in the chat"),
     ("n", ["The photo of the plate, the five measurements, how wide and how long one brass insert is.", "For each row of the table: good, tight (how much you took off) or loose.", "A photo of every place where something stopped, with a ruler beside the gap.",
            "Photos into the deep square hole and along the long lips, after cleaning.", "After the first build of the building sheet: a short video. Arms down and back, leg from flat to over the nose, a gentle shake."]),
     ("p", "**Do not print the strong black parts before these answers are in.** The gaps get their final numbers from them."),
    ]
    K.sheet(f"{PK}/KEDGE_v37_after_the_print.pdf", "The big dart plate is done. Now what?", bl)
    print("wrote", f"{PK}/KEDGE_v37_after_the_print.pdf")
