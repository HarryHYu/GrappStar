"""Pictures from the drawing.  python render.py  (vtk, matplotlib)"""
import os, sys, numpy as np, vtk
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from vtk.util.numpy_support import vtk_to_numpy
import parts as P, check as C
COL = dict(rail_rear="#8fa3b5", rail_front="#a9b9c8", splice="#5f7386", sled="#e08a2b", pusher="#f0b060", hook="#c8372d", hook_block="#5f7386", spring_pin="#333333", bumper="#222222", red_bar="#e01f1f", rear_foot="#5f7386", front_leg="#6f8396",
           winch_box="#3b7dc4", winch_cheek="#6ba3dd", drum="#c9a227", crank="#e08a2b", pawl="#2f9e6b", line_tray="#9cc3e6", scoop="#6b8e4e", deck="#d8ded8", spring="#444444", line="#d11a8a")
def actor(m, col):
    p = vtk.vtkPoints(); [p.InsertNextPoint(*q) for q in m.vertices]; c = vtk.vtkCellArray()
    for t in m.faces: c.InsertNextCell(3); [c.InsertCellPoint(int(i)) for i in t]
    d = vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c); n = vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SplittingOn(); n.SetFeatureAngle(30)
    k = vtk.vtkPolyDataMapper(); k.SetInputConnection(n.GetOutputPort()); A = vtk.vtkActor(); A.SetMapper(k); g = A.GetProperty(); g.SetColor(*[int(col[i:i+2], 16)/255 for i in (1, 3, 5)]); g.SetAmbient(.3); g.SetDiffuse(.75); return A
def shot(o, eye, at, scale, size=(1500, 1000), pts=()):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); [r.AddActor(actor(m, next(COL[k] for k in sorted(COL, key=len, reverse=True) if n.startswith(k)))) for n, m in o.items()]
    c = r.GetActiveCamera(); c.SetPosition(*eye); c.SetFocalPoint(*at); c.SetViewUp(0, 0, 1); c.ParallelProjectionOn(); c.SetParallelScale(scale)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r); r.ResetCameraClippingRange(); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update(); im = f.GetOutput(); x, y, _ = im.GetDimensions(); a = vtk_to_numpy(im.GetPointData().GetScalars()).reshape(y, x, -1)[::-1]; q2 = []
    for q in pts: r.SetWorldPoint(*q, 1); r.WorldToDisplay(); d = r.GetDisplayPoint(); q2.append((d[0], y-d[1]))
    return a, q2
def picture(name, o, eye, at, scale, labels, size=(1500, 1000)):
    """labels: text, point in space, place of the text in the picture (0..1)"""
    a, q = shot(o, eye, at, scale, size, [l[1] for l in labels]); f = plt.figure(figsize=(size[0]/100, size[1]/100), dpi=100); x = f.add_axes([0, 0, 1, 1]); x.imshow(a); x.axis("off")
    for (t, _, (u, v)), d in zip(labels, q): x.annotate(t, d, (u*size[0], v*size[1]), fontsize=15, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="#333", lw=1.2), bbox=dict(fc="white", ec="#888", pad=3))
    f.savefig(f"{P.H}/img/{name}.png"); plt.close(f)
def whole(bar=True):
    o = {n: C.mesh(w) for n, w in P.assembled().items() if bar or n != "red_bar"}; X = np.linalg.inv(C.deck_inv())
    s = C.scoop(.60); s = C.mv(s, (C.seat(s, C.mesh(P.pusher())), 0, 0)); s.apply_transform(X); o["scoop"] = s; sp = C.spring(0); sp.apply_transform(X); o["spring"] = sp
    o["deck"] = C.mesh(P.box(-30, P.WX+P.BX-4.1, -75, 75, -8, -.1)); return o
def rp(x, y, z): X, Z = P.pt(x, z); return X, y, Z
if __name__ == "__main__":
    o = whole(); d = P.WX
    picture("whole", o, (900, -1500, 900), (200, 0, 115), 190, [("scoop, blunt end first", rp(125, -40, 14), (.16, .32)), ("red bar", rp(147, 0, 26), (.40, .10)), (f"rail, {(P.X1-P.X0)/10:.0f} cm", rp(215, -26, 0), (.62, .22)), ("soft rings", rp(P.STOP_X-12, -30, -5), (.76, .13)), ("two hooks", rp(-6, -16, 35), (.10, .55)), ("line leaves here, low", (d+40, 0, 37), (.88, .93)), ("tray for the loose line", (d, 10, 58), (.88, .55)), ("crank", (d+20, -26, 20), (.70, .95)), ("sled", rp(60, -30, -4), (.30, .80))])
    p = whole(False); [p.pop(k) for k in ("scoop",)]; picture("hooks", p, tuple(np.array(rp(-300, -420, 430))), rp(25, 0, 10), 75, [("each hook has its own cord", rp(-3, -16, 40), (.20, .12)), ("pusher", rp(40, 0, 32), (.62, .10)), ("its nose blocks the edge of the sled", rp(6.5, -16, 5), (.72, .82)), ("groove for the rubber band", rp(-2, -16, 10.5), (.22, .60)), ("hole for the safety cord", rp(-38.5, 0, 0), (.20, .88)), ("pin", rp(-20, 0, 9.5), (.12, .74))])
    t = {k: v for k, v in o.items() if k in ("winch_box", "drum", "crank", "pawl", "winch_cheek", "deck", "line_tray")}; [t.pop(k) for k in ("winch_cheek", "line_tray")]; picture("winch", t, (d+500, -900, 330), (d+5, 0, 25), 62, [("tab, push it forward to lift the pawl", (d+9, -13, 66), (.55, .05)), ("drum", (d+13, 11, 38), (.90, .34)), ("crank", (d+33, -55, 23), (.50, .90)), ("rover's deck", (d-60, -75, 0), (.14, .62))])
