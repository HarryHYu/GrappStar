"""mo5b_far: soft change between the plain and the blended pictures (golden rope), so that the ground does not turn soft or crisp at a stroke.
  python far_soften.py shutter    pictures 109 to 114 (straight after the blended ones): the exposure time gets shorter little by little, then plain from 115 on
  python far_soften.py mix PLAIN BLENDED OUT    pictures 89 to 91: 89 plain, 90 and 91 mixed as light from the plain (GS_MOMENTS=1) and the blended picture (GS_MOMENTS=16) of the same moment; three picture folders
The pictures land in GS_FRAMES like those of film.py; pack them with film.py pack."""
import os, sys, math, json, numpy as np
os.environ["GS_ROVER"], os.environ["GS_SOLAR"] = "2.4", str(int(__import__("timeline").solar("mo5b_far")))      # the big rover: film.py finds it out from its command line
from PIL import Image
SHUTTER = {109: 0.42, 110: 0.34, 111: 0.26, 112: 0.18, 113: 0.11, 114: 0.05}; MIX = {89: 1.0, 90: 0.7, 91: 0.35}      # share of a picture's time; share of the plain picture


def shutter():
    import film; film.load(); s = film.SHOTS["mo5b_far"]

    def blurred(sc, fr, i, n, p, spp):                              # like film.blurred, with its own exposure time and a few more light samples
        import bpy, anim as A
        S = 0; m = {}; had, own = sc.cycles.samples, sc.render.use_motion_blur; sc.render.use_motion_blur = False; q = p[:-4] + "_"
        for j in range(n):
            x = i + ((j + 0.5) / n - 0.5) * SHUTTER[i]; fr(x); sc.frame_set(math.floor(x) + 10, subframe=x - math.floor(x)); sc.cycles.samples = 6; sc.cycles.seed = j; bpy.context.view_layer.update()
            if j == n // 2: m = {k: A.seen(sc.camera, v) for k, v in fr.marks(i).items()}
            sc.render.filepath = q; sc.render.use_file_extension = True; bpy.ops.render.render(write_still=True); S = S + (np.asarray(Image.open(q + ".png").convert("RGB"), np.float32) / 255) ** 2.2
        os.remove(q + ".png"); sc.cycles.samples = had; sc.cycles.seed = 0; sc.render.use_motion_blur = own; json.dump(m, open(p[:-4] + ".json", "w")); Image.fromarray(np.uint8(np.clip((S / n) ** (1 / 2.2) * 255 + 0.5, 0, 255))).save(p)
    film.blurred = blurred; film.moments = lambda name, i: 8 if i in SHUTTER else 1
    film.pictures("mo5b_far", sorted(SHUTTER), 1920, 1080, s.get("spp", 16), os.path.join(os.environ["GS_FRAMES"], "toons", "mo5b_far"), 4)


def mix(a, b, o):
    L = lambda d, i: (np.asarray(Image.open(os.path.join(d, "%04d.png" % i)).convert("RGB"), np.float32) / 255) ** 2.2
    for i, w in MIX.items(): Image.fromarray(np.uint8(np.clip((L(a, i) * w + L(b, i) * (1 - w)) ** (1 / 2.2) * 255 + 0.5, 0, 255))).save(os.path.join(o, "%04d.png" % i))


if __name__ == "__main__": shutter() if sys.argv[1] == "shutter" else mix(*sys.argv[2:5])
