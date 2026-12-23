"""Pictures from the CAD: 1 whole machine on a rover front, 2 breech close up with names, 3 three poses.  python render.py  (needs vtk, matplotlib)"""
import os, numpy as np, vtk
from vtk.util.numpy_support import vtk_to_numpy
from cad import *
from check import pose, tilt, rot
IMG = os.path.join(HERE, "..", "img")
COL = dict(breech="#8fa3b5", muzzle="#8fa3b5", bracket="#5f7386", sled="#e08a2b", drum="#3b7dc4", hub="#c9a227", collar="#c9a227", fork="#7a5bb0",
           pawl="#2f9e6b", sear="#c8372d", bumperL="#222222", bumperR="#222222", motor="#b8b8b8", metal_hub="#d9d9d9", servo_trigger="#4d4d4d",
           servo_clutch="#4d4d4d", pivot="#333333", stop="#333333", stirrup="#e01f1f", anchor_rod="#2b2b2b", head="#6b8e4e", band="#e3b777", line="#d11a8a", strap="#e3b777", rover="#cfd8cf", wheel="#555555")
def actor(w, col):
    v, t = (w.combine().val() if isinstance(w, cq.Workplane) else w).tessellate(.08, .25)
    p = vtk.vtkPoints(); [p.InsertNextPoint(*q.toTuple()) for q in v]; c = vtk.vtkCellArray()
    for a in t:
        c.InsertNextCell(3); [c.InsertCellPoint(i) for i in a]
    d = vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SplittingOn(); n.SetFeatureAngle(30)
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); A = vtk.vtkActor(); A.SetMapper(m)
    A.GetProperty().SetColor(*[int(col[i:i+2], 16)/255 for i in (1, 3, 5)]); A.GetProperty().SetAmbient(.3); A.GetProperty().SetDiffuse(.75); A.GetProperty().SetSpecular(.12)
    return A
def shot(parts, eye, at, up=(0, 0, 1), size=(1400, 900), scale=None, pts=()):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for k, w in parts.items(): ren.AddActor(actor(w, COL.get(k.rstrip("0123456789-"), "#444444")))
    cam = ren.GetActiveCamera(); cam.SetPosition(*eye); cam.SetFocalPoint(*at); cam.SetViewUp(*up); cam.ParallelProjectionOn(); cam.SetParallelScale(scale)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(*size); win.AddRenderer(ren); ren.ResetCameraClippingRange(); win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update(); im = f.GetOutput(); w, h, _ = im.GetDimensions()
    a = vtk_to_numpy(im.GetPointData().GetScalars()).reshape(h, w, -1)[::-1]
    out = []
    for q in pts:
        ren.SetWorldPoint(*q, 1); ren.WorldToDisplay(); d = ren.GetDisplayPoint(); out.append((d[0], h-d[1]))
    return a, out
def seg(a, b, r):
    a, b = cq.Vector(*a), cq.Vector(*b); return cq.Workplane(obj=cq.Solid.makeCylinder(r, (b-a).Length, a, b-a))
def bands(sx):
    o = {}
    for i, (k, z) in enumerate([(a, b) for a in (-1, 1) for b in (-1, 1)]): o[f"band{i}"] = seg((sx+2, k*RY, z*10), (MUZ_X1+2, k*RY, z*10), 1.7 if sx < 100 else 2.3)
    for i, k in enumerate((-1, 1)):
        t = cq.Workplane("XZ").center(MUZ_X1+1, 0).circle(12).circle(8).extrude(4).translate((0, k*RY+2, 0)); o[f"band{4+i}"] = t.intersect(box(MUZ_X1+1, 400, -60, 60, -30, 30))
    return o
def head(x):
    """a stand-in for any blunt anchor head, not a design"""
    return cq.Workplane("XY").polyline([(x, -10), (x+18, -42), (x+75, -12), (x+82, 0), (x+75, 12), (x+18, 42), (x, 10)]).close().extrude(16).translate((0, 0, -11)).edges("|Z").fillet(4)
def full(name, bracket_too=True):
    o = pose(name); sx = HOME_X if name == "home" else DRAWN_X
    o.update(bands(sx)); o["line"] = seg((DX, 0, 0), (sx+13, 0, 0), .8)
    hx = sx+14+304; o["head"] = head(hx-4)
    if not bracket_too: o.pop("bracket"); o.pop("pivot"); o.pop("stop")
    return o
if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    def label(ax, items, pts):
        for (t, xy), p in zip(items, pts):
            ax.annotate(t, xy=p, xytext=xy, fontsize=11, ha="center", va="center", bbox=dict(fc="white", ec="#999", boxstyle="round,pad=.25"), arrowprops=dict(arrowstyle="-", color="#333", lw=1))
    # 1: whole launcher, drawn, red bar on
    def P(x, y, z, d=UP_DEG):
        a = math.radians(d); X, Z = x-PIV_X, z-PIV_Z; return (PIV_X+X*math.cos(a)-Z*math.sin(a), y, PIV_Z+X*math.sin(a)+Z*math.cos(a))
    o = tilt(full("drawn_red"), UP_DEG)
    names = [("anchor head\n(any blunt shape)", (1240, 330), P(420, 0, 5)), ("two carbon tubes", (980, 330), P(230, 30, 5)), ("muzzle with funnel", (820, 60), P(352, 34, 8)),
             ("rubber tubes,\nstretched", (560, 130), P(220, 30, 10)), ("red transport bar,\ntaken off by hand", (330, 230), P(113, 45, 22)), ("sled", (860, 560), P(108, -30, 0)),
             ("motor", (110, 420), P(16, 100, 3)), ("foot on the rover's\nfront edge", (200, 830), (PIV_X-46, -20, PIV_Z-18)), ("hinge", (560, 840), (PIV_X, -30, PIV_Z)), ("trigger servo", (640, 760), P(0, -43, 20))]
    im, q = shot(o, (420, -900, 850), (170, 15, 80), scale=235, pts=[n[2] for n in names])
    fig = plt.figure(figsize=(14, 9), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im); ax.axis("off"); label(ax, [(n[0], n[1]) for n in names], q); fig.savefig(os.path.join(IMG, "whole.png")); plt.close()
    # 3: side view on a rover: throw and pull
    fig, axs = plt.subplots(2, 1, figsize=(13, 10), dpi=100); gz = PIV_Z-PIV_H
    for ax, deg, name in zip(axs, (UP_DEG, 0), ("free", "home")):
        o = full(name); 
        if name == "home":
            for k in ("anchor_rod", "head"): o.pop(k)
            o["line"] = seg((DX, 0, 0), (700, 0, 0), 1.0)
        o = tilt(o, deg); xr = PIV_X-46
        o["rover"] = box(xr-380, xr, -90, 90, PIV_Z-20, PIV_Z+16).edges("|Y").fillet(5)
        for i, x in enumerate((xr-50, xr-350)): o[f"wheel{i}"] = cyl("y", 60, -130, -92, x, gz+60)
        im, q = shot(o, (150, -2000, 60), (130, 0, 60), scale=210, size=(1300, 500), pts=[(-500, 0, gz), (900, 0, gz)] + ([(PIV_X, 0, PIV_Z), P(360, 0, 0)] if deg else [(560, 0, 0), (560, 0, gz)]))
        ax.imshow(im); ax.axis("off"); ax.plot([0, 1300], [q[0][1]]*2, color="#7a5c3a", lw=3); ax.set_xlim(0, 1300); ax.set_ylim(500, 0)
        if deg: ax.set_title("Throw: barrel up at 38 degrees, held by a rubber strap (strap not drawn)", fontsize=13)
        else:
            ax.set_title("Pull: the tight line itself swings the barrel down, so it leaves 12 cm above the ground", fontsize=13)
            ax.annotate("", q[2], q[3], arrowprops=dict(arrowstyle="<->", color="#c00"))
            ax.text(q[2][0]+10, (q[2][1]+q[3][1])/2, "12 cm", color="#c00", fontsize=13, va="center")
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "throw_and_pull.png")); plt.close()
    # 2: breech close up from above
    o = full("drawn_red", False); o.pop("stirrup")
    names = [("trigger servo", (250, 90), (-2, -40, 34)), ("red hook holds the sled", (760, 60), (20, 0, 17)), ("sled, drawn", (1240, 300), (85, 0, 5)), ("drum with line", (160, 560), (12, -6, -2)),
             ("pawl: drum can only wind in", (330, 830), (8, 15, 10)), ("clutch ring and its fork", (700, 850), (18, 27, 25)), ("clutch servo", (1010, 830), (15, 50, 24)), ("motor", (1260, 700), (24, 95, 0))]
    im, q = shot(o, (-330, 420, 620), (38, 25, 0), scale=85, pts=[n[2] for n in names])
    fig = plt.figure(figsize=(14, 9), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im); ax.axis("off"); label(ax, [(n[0], n[1]) for n in names], q); fig.savefig(os.path.join(IMG, "breech.png")); plt.close()
