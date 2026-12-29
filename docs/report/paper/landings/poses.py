"""Small grey pictures of last poses:   python poses.py MODELS OUT.png POSE_FILE "words" [POSE_FILE "words" ...]   (POSE_FILE from ./landings ... pose=NAME, ground class 4)"""
import os, sys
os.environ.setdefault("MUJOCO_GL", "egl"); import mujoco, numpy as np; from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]; P = list(zip(sys.argv[3::2], sys.argv[4::2])); x = open(D + "/today_11.xml").read()
x = x.replace("<asset>", '<visual><headlight ambient="0.25 0.25 0.25" diffuse="0.35 0.35 0.35"/><global offwidth="900" offheight="700"/></visual><asset>', 1).replace("<worldbody>", '<worldbody><light pos="-1 -1.5 2" dir="0.4 0.6 -0.8" diffuse="0.7 0.7 0.7" castshadow="true" directional="true"/>', 1)
m = mujoco.MjModel.from_xml_string(x); d = mujoco.MjData(m); im = Image.new("RGB", (1500, 440), "white"); w = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19); R = mujoco.Renderer(m, 380, 490)
for g in range(m.ngeom): n = m.geom(g).name; t = m.geom_contype[g]; v = {1: 0.72, 4: 0.5, 8: 0.05, 16: 0.05}.get(int(t), 0.22); v = 0.95 if n.startswith("leg") else 0.02 if n.startswith("pod") else v; m.geom_rgba[g] = [v, v, v, 1]; m.geom_size[g] *= 2 if t == 8 else 1
for i, (p, words) in enumerate(P):
    L = open(p).read().split("\n"); d.qpos[:] = [float(q) for q in L[1].split()]; m.hfield_data[:] = [float(q) for q in L[2].split()]; mujoco.mj_forward(m, d); c = mujoco.MjvCamera(); c.lookat[:] = d.body("hull").xpos; c.distance = 0.5; c.elevation = -28; ax = d.body("hull").xmat[[0, 3]]; c.azimuth = np.degrees(np.arctan2(ax[1], ax[0])) + 62
    R._gl_context.make_current(); mujoco.mjr_uploadHField(m, R._mjr_context, 0); o = mujoco.MjvOption(); o.geomgroup[:] = 1; R.update_scene(d, c, o); im.paste(Image.fromarray(R.render()).convert("L").convert("RGB"), (i * 505, 0)); w.text((i * 505 + 4, 388), words, font=f, fill="black")
im = im.convert("L").quantize(32); im.save(out, optimize=True); print(os.path.getsize(out) // 1000, "kB")
