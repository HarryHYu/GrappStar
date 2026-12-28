"""en3c_card, the end, plain: the steel word of the title stands in the dark, one light goes over it once, then it stays. over_card.py writes the name, the year and the credits under it.
The letters are those of the title (film_title.py). No name stands in here or in the raw pictures."""
import math
from anim import *
from film import shot
import film_title as TI
GO = (0.25, 2.75)                                                        # the light passes over the word (s); from 3.0 s on nothing moves: join.HELD


def _floor():
    """black, smooth, a little dull: one sees the word in it, not more"""
    m = bpy.data.materials.new("card_floor"); m.use_nodes = True; b = [q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]; b.inputs["Base Color"].default_value = (0.008, 0.008, 0.009, 1); b.inputs["Roughness"].default_value = 0.22
    me = bpy.data.meshes.new("card_floor"); me.from_pydata([(-60, -14, 0), (60, -14, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new("card_floor", me); bpy.context.scene.collection.objects.link(o); return o


@shot("en3c_card", spp=32, noise=0.02, ev=0.0, blur=False)
def en3c_card(o):
    import film_build as BU
    sc = bpy.context.scene; E.world((0.0, 0.0, 0.0), 0.0); q = TI.LOOKS["graze"]
    mats = [TI.steel("card_face", q["face"], 0.30, bump=0.35), TI.steel("card_edge", q["edge"], 0.20, bump=0.3), TI.steel("card_side", tuple(c * 0.8 for c in q["face"]), 0.34)]; L_ = [TI.letter(c, mats) for c in TI.NAME]; x = -TI.WIDE / 2
    for c, ob in zip(TI.NAME, L_): w = TI.LET[c][2] * TI.THIN; ob.location = (x + w / 2, 0, 0); x += w + TI.GAP
    _floor(); cold = (0.86, 0.93, 1.0)
    top = E.area("card_top", (0, 0.5, 3.4), (0, 0, 0.5), (7.0, 0.35), 1.0, cold); rim = E.area("card_rim", (0, 3.2, 1.6), (0, 0, 0.6), (7.0, 0.5), 1.0, cold); front = E.area("card_front", (0, -5.5, 3.2), (0, 0, 0.5), (6.0, 0.8), 1.0, cold); sweep = E.area("card_sweep", (0, -2.6, 1.3), (0, 0, 0.5), (0.30, 2.6), 1.0, (1, 1, 1))
    [BU.FI.only(l, L_) for l in (rim, front, sweep)]
    cam = sc.camera or E.camera((0, -7, 0.5), (0, 0, 0.5), 35); cam.data.dof.use_dof = False; put(cam, (0.0, -7.6, 0.42), (0.0, 0, 0.36), 36)
    def fr(i):
        t = min(i / FPS, 3.0); on = soft(t / 1.6); k = lin((t - GO[0]) / (GO[1] - GO[0])); sx = -4.6 + 9.2 * k; sweep.location = (sx, -2.6, 1.2); E.look_at(sweep, (sx * 0.9, 0, 0.5)); sweep.data.energy = 95 * math.sin(math.pi * k) ** 0.5 * soft(k / 0.2) * soft((1 - k) / 0.2) + 1e-4
        top.data.energy = 90 * on; rim.data.energy = 260 * on; front.data.energy = 230 * on
    fr.marks = lambda i: {}; return fr
