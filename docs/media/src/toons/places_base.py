"""places of the parts of bu2b that got a label after the pictures were made -> over_base_places.json {picture: {name: [x, y], name.l/.t/.r/.b}}.   ~/gs_render/venv/bin/python -B places_base.py
places_base.py next    adds the first pictures of bu3b, where the same labels fade away (counted on from bu2b)"""
if __name__ == "__main__":
    import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; NEXT = "next" in sys.argv; SHOT = "bu3b_drop" if NEXT else "bu2b_launcher"; OFF = 456 if NEXT else 0; sys.argv = ["film.py", "render", SHOT]
    import film, bpy, toon as K, gs_render as Rr, numpy as np; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wc; film.load()
    Rr.clean(); K._m.clear(); sc = Rr.setup(1920, 1080, 1, threads=2); fr = film.SHOTS[SHOT]["f"](dict(w=1920, h=1080)); cam = sc.camera; R = json.load(open(os.path.join(HERE, "over_base_places.json"))) if NEXT else {}; at = {}; f = lambda x: round(float(x), 4)
    def find(look, ks):
        fr(look); sc.frame_set(look + 10)
        for q in bpy.data.objects: q.hide_viewport = q.hide_render
        bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); c = cam.matrix_world.translation; F = cam.matrix_world.to_3x3(); tr, br, bl, tl = cam.data.view_frame(scene=sc); H = {k: [] for k in ks}
        for y in range(0, 1080, 4):                                                # the middle of what the eye sees of the part
            for x in range(0, 1920, 4):
                h = sc.ray_cast(dep, c, (F @ (tl + (tr - tl) * (x / 1920) + (bl - tl) * (y / 1080))).normalized())
                for k, n in ((k, J[k]) for k in ks):
                    if h[0] and h[4].name == n: H[k].append((x, y, *h[1]))
        for k, n in ((k, J[k]) for k in ks):
            h = np.array(H[k]); m = h[np.argmin(np.linalg.norm(h[:, :2] - WANT.get(k, h[:, :2].mean(0)), axis=1))]; at[k] = bpy.data.objects[n].matrix_world.inverted() @ Vector(m[2:]); print(k, len(h), m[:2])
        for q in bpy.data.objects: q.hide_viewport = False

    WANT = dict(switch=np.array((574.0, 176.0)))                                  # its plate with the screw, not the middle of the lever
    J = dict(fuse="base_frame_fuse_20a", sensor="base_frame_perfboard", switch="base_launch_sw_seated", power="el_red", video="el_av", star0="el_computer", star1="el_driver", star2="el_av_end", star3="el_battery"); G = ((345, 312, 388, ("fuse", "sensor")), (430, 398, 456, ("switch", "power", "video")), (291, 286, 298, ("star0",)), (303, 298, 310, ("star1",)), (315, 310, 322, ("star2",)), (399, 394, 406, ("star3",)))      # picture to look for them, from, to, parts
    if NEXT: G = ((0, 0, 9, ("switch", "power", "video")),)
    for look, first, last, ks in G:
        find(look, ks)
    for i, ks in ((i, ks) for _, a_, b_, ks in G for i in range(a_, b_)):
        fr(i); sc.frame_set(i + 10); bpy.context.view_layer.update(); r = R.setdefault(str(i + OFF), {})
        for k, n in ((k, J[k]) for k in ks):
            o = bpy.data.objects[n]; v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); P = np.array([(lambda s: (s.x, 1 - s.y))(wc(sc, cam, o.matrix_world @ Vector(x))) for x in v.reshape(-1, 3)[::max(1, len(v) // 900)]]); s = wc(sc, cam, o.matrix_world @ at[k]); r[k] = [f(s.x), f(1 - s.y)]
            if k[:4] == "star": r["glint"] = [*r.pop(k), 1]; continue          # the click star of an electronic part: film_build.py puts it in the dart's frame, here is the right place
            for q, a, g in (("l", 0, np.argmin), ("r", 0, np.argmax), ("t", 1, np.argmin), ("b", 1, np.argmax)): j = g(P[:, a]); r[f"{k}.{q}"] = [f(P[j, 0]), f(P[j, 1])]
    json.dump(R, open(os.path.join(HERE, "over_base_places.json"), "w"), separators=(",", ":"))
