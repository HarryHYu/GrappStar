"""Pictures from the drawing.  python render.py  (vtk, matplotlib)"""
import math, numpy as np, vtk, trimesh, parts as P, check as C
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from vtk.util.numpy_support import vtk_to_numpy
COL = dict(ground="#c8372d", spindle="#e08a2b", drum="#c9a227", base="#3b7dc4", tower="#9fb3c4", carriage="#2f9e6b", lid="#5fbf90", roller="#222222", finger="#7a5bb0", motor="#777777", soil="#d9cdb8", line="#d11a8a", rover="#d8ded8", band="#444444", key="#e08a2b")
def actor(m, col, op=1.):
    p = vtk.vtkPoints(); [p.InsertNextPoint(*q) for q in m.vertices]; c = vtk.vtkCellArray()
    for t in m.faces: c.InsertNextCell(3); [c.InsertCellPoint(int(i)) for i in t]
    d = vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c); n = vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SplittingOn(); n.SetFeatureAngle(30); k = vtk.vtkPolyDataMapper(); k.SetInputConnection(n.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(k); g = a.GetProperty(); g.SetColor(*[int(col[i:i+2], 16)/255 for i in (1, 3, 5)]); g.SetAmbient(.35); g.SetDiffuse(.7); g.SetOpacity(op); return a
def picture(name, o, eye, at, scale, labels, size, font=13.5):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); [r.AddActor(actor(m, COL[n.split("_")[0]])) for n, m in o.items()]; c = r.GetActiveCamera(); c.SetPosition(*eye); c.SetFocalPoint(*at); c.SetViewUp(0, 0, 1); c.ParallelProjectionOn(); c.SetParallelScale(scale)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r); r.ResetCameraClippingRange(); w.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update(); im = f.GetOutput(); x, y, _ = im.GetDimensions(); a = vtk_to_numpy(im.GetPointData().GetScalars()).reshape(y, x, -1)[::-1]
    g = plt.figure(figsize=(size[0]/100, size[1]/100), dpi=100); ax = g.add_axes([0, 0, 1, 1]); ax.imshow(a); ax.axis("off")
    for t, q, (u, v) in labels:
        if q is None: ax.text(u*size[0], v*size[1], t, fontsize=16, ha="center", va="center", weight="bold"); continue
        r.SetWorldPoint(*q, 1); r.WorldToDisplay(); d = r.GetDisplayPoint(); ax.annotate(t, (d[0], y-d[1]), (u*size[0], v*size[1]), fontsize=font, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#333", lw=1.1), bbox=dict(fc="white", ec="#888", pad=3))
    g.savefig(f"{P.H}/img/{name}.png"); plt.close(g)
def tube(pts, r=1.1): return trimesh.util.concatenate([P.hole(r, a, b, 10) for a, b in zip(pts, pts[1:])])
def machine(state, dx=0., y0=0.):
    """0 start, 1 screw in the ground, 2 let go and lifted, 3 winds"""
    d = {0: P.WAY, 1: 0., 2: P.WAY+P.LIFT, 3: P.WAY+P.LIFT}[state]; a = d/P.PITCH*360; o = dict(base=P.base(), tower=P.tower(), roller_a=P.rollers()[0], roller_b=P.rollers()[1]); o.update({k: P.up(m, d) for k, m in dict(carriage=P.carriage(), lid=P.lid(), finger=P.finger(), motor=P.motor()).items()}); o["spindle"] = C.rz(P.spindle(), a, d); o["drum"] = P.up(P.drum(), d)
    g = P.ground(); 
    if state == 0: g = C.rz(g, a, d)
    if state < 2: o["ground"] = g
    o["rover"] = P.box(P.U_X1+P.UT, 75, -50, 50, P.B0-18, P.B0+42); zl = P.RBZ-4; ya = 1.; dz = P.DLINE+2-(P.WAY+P.LIFT-d); top = [(-6, ya+4, dz), (P.RAX, ya, P.DLINE+2.2), (P.RAX-7, ya, P.DLINE-6)]; rng = np.random.default_rng(3); pile = [(rng.uniform(-78, -26), rng.uniform(-26, 26), P.B0+P.BT+2+.25*i) for i in range(26)]; bx = P.RBX+4
    if state < 2: o["line_a"] = tube([*top, *pile, (bx, ya, zl), (bx-10, ya, P.B0-2), (-70, 0, (d if state == 0 else 0)+40), (-9, 0, (d if state == 0 else 0)+6)]); o["line_loop"] = trimesh.creation.annulus(3.7, 5.6, 2., transform=trimesh.transformations.translation_matrix((0, 0, (d if state == 0 else 0)+6)))
    if state == 2: o["line_a"] = tube([*top, *pile, (bx, ya, zl), (bx-150, 0, 20)])
    if state == 3: o["line_a"] = tube([*top, (bx+7, ya, P.RBZ+3), (bx, ya, zl), (bx-150, 0, 40)])
    [m.apply_translation((dx, y0, 0)) for m in o.values()]; return o
if __name__ == "__main__":
    A = {}; Y = 0; S = (0, 1, 3)
    for i, s in enumerate(S):
        for k, m in machine(s, 0, -i*210.).items(): A[f"{k}_{i}"] = m
    A["soil"] = P.box(-200, 110, -530, 110, -104, 0); b = A.pop("soil"); A["soil"] = P.box(-20, 110, -530, 110, -112, -.2); A["soil"] = P.cut(A["soil"], P.box(-30, 0, -540, 120, -120, 5))
    e = lambda i, x, y, z: (x, y-i*210., z)
    picture("three_moments", A, (-1500, -210-420, 560), (0, -210, 118), 262, [("1  ready", None, (.18, .03)), ("2  screw in the ground", None, (.52, .03)), ("3  winds the rover back", None, (.80, .03)), ("ground screw", e(0, 0, 0, 60), (.06, .66)), ("motor rides up and down", e(1, -10, 15, P.C0+P.O_MF+12), (.37, .33)), ("fixed nut", e(1, -13, 5, P.B0+17), (.365, .50)), ("spindle: coarse screw,\nsame pitch as the red one", e(1, -10, -4, 80), (.635, .60)), ("tray, 5 m of loose line", e(0, -60, 25, 140), (.10, .38)), ("drum", e(2, -12, 0, P.DLINE), (.95, .22)), ("roller", e(2, P.RAX, 0, P.DLINE), (.64, .20)), ("rover", e(2, 40, -50, P.B0+20), (.955, .52)), ("line leaves here, 13 cm high", e(2, P.RBX, 0, P.RBZ), (.90, .66))], (1700, 1000))
    g = P.up(P.ground(), 0); q = P.trimesh.Trimesh(g.vertices+[0, -17, 0], g.faces); sp = P.spindle(); cutz = P.box(-40, 40, -40, 40, 0, 52); sp = trimesh.boolean.intersection([sp, cutz], engine="manifold")
    picture("lets_go", dict(spindle=sp, ground=q), (-260, -420, -40), (0, -8, 16), 34, [("slot, open on one side only", (-4, -10, 17), (.22, .16)), ("T head slides out sideways", (-6.5, -17, 17), (.20, .80)), ("round neck, here sits the line", (0, -20, 6), (.80, .84)), ("spindle", (9, -5, 40), (.84, .20))], (1100, 800))
    k = P.up(P.key(), 0); picture("first_hour", dict(key=k, ground=P.trimesh.Trimesh(g.vertices, g.faces), soil=P.cut(P.box(-60, 60, 0, 60, -108, -.2), P.box(0, 0.01, 0, .01, 0, .01))), (-260, -520, 260), (0, 0, -30), 78, [("hand key", (-34, 0, 18), (.20, .08)), ("line tied\nround the neck", (0, -4, 6), (.80, .38)), ("10 cm screw", (0, -5, -50), (.78, .72))], (1000, 900), 30)
