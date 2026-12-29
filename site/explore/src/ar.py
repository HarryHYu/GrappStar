"""The same models in true size for a real table: ar/*.glb (Android) and ar/*.usdz (iPhone, iPad). Metres, y up, standing on the floor.
    <python with numpy, meshoptimizer, usd-core> src/ar.py machine.json MODELS [OUTFOLDER]"""
import os, sys, json, struct, tempfile, zipfile
import numpy as np
from common import C, load, pieces
from pxr import Usd, UsdGeom, UsdShade, UsdUtils, Sdf, Gf, Vt

CFG, src, meta, owner = load(sys.argv[1], sys.argv[2]); objs = meta["objects"]
OUT = os.path.join(os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(sys.argv[1]))), "ar"); os.makedirs(OUT, exist_ok=True)


def lying(pivot):
    """turns the group that has this joint level, nose along +x"""
    p = meta["extra"]["piv"][pivot]; x, y = np.array(p["x"]), np.array(p["y"]); return np.stack([-x, -y, np.cross(x, y)])
linear = lambda h: [((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]


def creased(v, f, angle=48.0):
    """smooth normals, sharp where two faces meet at more than the angle"""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).astype(float)          # length = twice the area
    u = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); lim = np.cos(np.radians(angle))
    corner_v = f.reshape(-1); corner_f = np.repeat(np.arange(len(f)), 3); order = np.argsort(corner_v, kind="stable"); cuts = np.r_[0, np.flatnonzero(np.diff(corner_v[order])) + 1, len(order)]
    out = np.zeros((len(corner_v), 3))
    for a, b in zip(cuts[:-1], cuts[1:]):
        c = order[a:b]; k = corner_f[c]; out[c] = ((u[k] @ u[k].T) > lim) @ n[k]
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12); out[np.linalg.norm(out, axis=1) < 0.5] = (0, 0, 1)
    key = np.c_[corner_v, np.round(out * 100).astype(np.int64)]
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return v[corner_v[first]], out[first], inv.reshape(-1, 3)


def model(group, lean, level=None):
    """-> {material: (points in metres, normals, triangles)}"""
    groups = {}
    for i, mat, v, f in pieces(src, meta, lean):
        if group and CFG["parts"][owner[i]].get("group") != group: continue
        groups.setdefault(mat, []).append((v.astype(float), f))
    out = {}
    for mat, g in sorted(groups.items()):
        V, F, n = [], [], 0
        for v, f in g: V.append(v); F.append(f + n); n += len(v)
        v, f = np.vstack(V), np.vstack(F)
        if level: v = v @ lying(level).T
        out[mat] = [np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / 1000.0, f]
    lo = np.min([v.min(0) for v, _ in out.values()], 0); hi = np.max([v.max(0) for v, _ in out.values()], 0)
    move = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])
    return {m: creased(v - move, f) for m, (v, f) in out.items()}, hi - lo


def glb(path, m):
    blob, views, acc, prims, mats = bytearray(), [], [], [], []
    def put(a, kind, comp, target, minmax=False):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes())
        d = dict(bufferView=len(views) - 1, componentType=comp, count=len(a) if a.ndim > 1 else a.size, type=kind)
        if minmax: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(d); return len(acc) - 1
    for name, (v, n, f) in m.items():
        colour, metal, rough, *alpha = C[name]; small = len(v) < 65535
        mats.append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=linear(colour) + [alpha[0] if alpha else 1.0], metallicFactor=metal, roughnessFactor=rough), doubleSided=True, **(dict(alphaMode="BLEND") if alpha else {})))
        prims.append(dict(attributes=dict(POSITION=put(v.astype(np.float32), "VEC3", 5126, 34962, True), NORMAL=put(n.astype(np.float32), "VEC3", 5126, 34962)),
                          indices=put(f.astype(np.uint16 if small else np.uint32).reshape(-1), "SCALAR", 5123 if small else 5125, 34963), material=len(mats) - 1))
    while len(blob) % 4: blob.append(0)
    j = json.dumps(dict(asset=dict(version="2.0", generator="ar.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=CFG["name"])], meshes=[dict(primitives=prims)],
                        materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))]), separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob))


def usdz(path, m):
    with tempfile.TemporaryDirectory() as d:
        usdc = os.path.join(d, "model.usdc"); st = Usd.Stage.CreateNew(usdc); UsdGeom.SetStageMetersPerUnit(st, 1.0); UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.y)
        root = UsdGeom.Xform.Define(st, "/Machine"); st.SetDefaultPrim(root.GetPrim()); Usd.ModelAPI(root.GetPrim()).SetKind("component")
        for name, (v, n, f) in m.items():
            colour, metal, rough, *alpha = C[name]
            mat = UsdShade.Material.Define(st, f"/Machine/Materials/{name}"); sh = UsdShade.Shader.Define(st, f"/Machine/Materials/{name}/Surface"); sh.CreateIdAttr("UsdPreviewSurface")
            sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*linear(colour))); sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(float(metal)); sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(float(rough))
            if alpha: sh.CreateInput("opacity", Sdf.ValueTypeNames.Float).Set(float(alpha[0]))
            mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
            g = UsdGeom.Mesh.Define(st, f"/Machine/{name}"); pts = Vt.Vec3fArray.FromNumpy(v.astype(np.float32))
            g.CreatePointsAttr(pts); g.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(f), 3, np.int32))); g.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(f.astype(np.int32).reshape(-1)))
            g.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(n.astype(np.float32))); g.SetNormalsInterpolation(UsdGeom.Tokens.vertex); g.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none); g.CreateDoubleSidedAttr(True)
            g.CreateExtentAttr(UsdGeom.PointBased.ComputeExtent(pts)); UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(mat)
        st.GetRootLayer().Save()
        if os.path.exists(path): os.remove(path)
        if not UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(usdc), path): sys.exit("usdz failed")


def check(path):
    """open it again and hold it against Apple's rules for a .usdz"""
    with zipfile.ZipFile(path) as z, open(path, "rb") as raw:
        for i in z.infolist():
            raw.seek(i.header_offset + 26); a, b = struct.unpack("<HH", raw.read(4)); at = i.header_offset + 30 + a + b
            assert i.compress_type == 0, "compressed"; assert at % 64 == 0, "not on a 64 byte boundary"; assert i.filename.endswith((".usdc", ".png", ".jpg")), i.filename
        assert z.infolist()[0].filename.endswith(".usdc")
    st = Usd.Stage.Open(path); assert st and st.GetDefaultPrim(); assert UsdGeom.GetStageMetersPerUnit(st) == 1.0 and UsdGeom.GetStageUpAxis(st) == "Y"
    box = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_]).ComputeWorldBound(st.GetDefaultPrim()).ComputeAlignedRange()
    return box


if __name__ == "__main__":
    for one in CFG.get("ar", []):
        name = one["file"]; m, size = model(one.get("group"), one.get("thin", 2.0), one.get("level")); a, b = os.path.join(OUT, name + ".glb"), os.path.join(OUT, name + ".usdz")
        glb(a, m); usdz(b, m); box = check(b)
        print(f"{name}: {sum(len(f) for _, _, f in m.values())} triangles, {len(m)} materials, size x y z {np.round(size * 1000).astype(int).tolist()} mm, floor {box.GetMin()[1]:.4f} m, "
              f"glb {os.path.getsize(a) / 1e6:.2f} MB, usdz {os.path.getsize(b) / 1e6:.2f} MB")
