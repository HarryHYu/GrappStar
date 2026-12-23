"""v37 round 4 (coordinator: the leg cheek at the held righting peak): a voxel finite-element model of ONE leg cheek driven by its rigid
leg coupler through the bore's contact (penalty contact with the fit's clearance, active set iterations; no friction).

The cheek is its x-z profile from the generator (the Ø 2 LEG_CHEEK_R circle and the tine circle TINE_C, hulled), extruded over the cheek's
length CH_Y0..CH_Y1, minus the drive bore (the coupler's shape + the fit) and the stub exit slot (3.5 wide, from the bore down, over the
stub's length); held where the tine meets the bridge (x >= 10). 8-node bricks on a 0.3 grid, isotropic E 3500 (PLA; the stresses scale
with the torque, not with E). It reports the stresses at the element centres for the torque per cheek T, both senses (CCW = the righting
sense): the 99.5th percentile (the single corner voxels are not stresses a part feels) and the maximum, split by direction: ACROSS the
layers for the leg printed crown down (z up: tension zz and the shears xz, yz) and the principal stress (in the layers).
  python3 legfe37.py OUT RES [json overrides]   -> RES/legfe37.json   (about 4 min; the generator's drive is the default)"""
import json, sys, math, time, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
import os
OUT, RES = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(OUT, "parts.json")))["P"]; FIT = P["FIT"]; LHX = FIT.get("leg_hex", FIT.get("snug", 0.03))      # the leg's hole over the small pin (its own number since round 10)
A = dict(h=0.3, R=P["LEG_CHEEK_R"], tine=tuple(P.get("TINE_C", (11.0, 3.0, 3.0))), y0=P["CH_Y0"], y1=P["CH_Y1"], bore_r=(P["LEG_CPL_D"] + 0.10) / 2,
         slot_deg=-90.0, slot_w=3.5, slot_y=[P["CH_Y0"] - 0.5, P["LEG_STUB"] + 0.4], fix_x=10.0, E=3500.0, nu=0.35, T=305.0, gap=LHX,
         nflat=P.get("LEG_CPL_NF", 1), hex_f=P.get("LEG_CPL_HF", 2.8) + LHX, hex_rot=P.get("LEG_CPL_ROT", 0.0),
         top_f=(P["LEG_CPL_FLAT"] + LHX) if not P.get("LEG_DRIVE_DEG") else None, flat_z=P["LEG_CPL_FLAT"] + LHX,
         drive_deg=P.get("LEG_DRIVE_DEG"), dgap=None)      # round 5: drive_deg = the cheek bore's flats (the others are relieved to the round);
                                                          # dgap = extra gap per flat (mm), a print error: which flats touch first
A.update(json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
h = A["h"]; R = A["R"]; tx_, tz_, tr_ = A["tine"]
xs = np.arange(-R - 0.5, tx_ + tr_ + 0.25, h); zs = np.arange(-R - 0.5, max(R, tz_ + tr_) + 0.5, h); ys = np.arange(A["y0"], A["y1"] - 1e-9, h)
nx, nz, ny = len(xs), len(zs), len(ys)
XC, YC, ZC = np.meshgrid(xs + h / 2, ys + h / 2, zs + h / 2, indexing="ij")          # voxel centres (i x, j y, k z)
# profile: convex hull of the cheek circle and the tine circle
def in_hull(x, z):
    d = math.hypot(tx_, tz_); a = math.atan2(tz_, tx_); g = math.acos((R - tr_) / d)
    ins = (x ** 2 + z ** 2 <= R ** 2) | ((x - tx_) ** 2 + (z - tz_) ** 2 <= tr_ ** 2)
    for s in (1, -1):                                   # the band between the two outer tangents
        nxv, nzv = math.cos(a + s * g), math.sin(a + s * g)
        ins_side = (x * nxv + z * nzv) <= R
        if s == 1: up = ins_side
        else: dn = ins_side
    t = (x * math.cos(a) + z * math.sin(a))
    band = up & dn & (t >= 0) & (t <= d)
    return ins | band
S = in_hull(XC, ZC)
NF = A.get("nflat", 1); HF = A.get("hex_f", 2.83); HROT = math.radians(A.get("hex_rot", 90.0))
ANG = [math.radians(a) for a in A["drive_deg"]] if A.get("drive_deg") else [HROT + 2 * math.pi * i / NF for i in range(NF)]
def in_bore(x, z):
    if NF == 1:
        return ((x ** 2 + z ** 2) <= A["bore_r"] ** 2) & (z <= A["flat_z"])
    ok = (x ** 2 + z ** 2) <= A["bore_r"] ** 2
    for a_ in ANG:
        ok &= (x * math.cos(a_) + z * math.sin(a_)) <= HF
    if A.get("top_f"): ok &= z <= A["top_f"]
    return ok
B = in_bore(XC, ZC)
S &= ~B
# the stub exit slot: a channel of width slot_w from the axis outward along slot_deg, over slot_y
sd = math.radians(A["slot_deg"]); ux, uz = math.cos(sd), math.sin(sd)
along = XC * ux + ZC * uz; across = -XC * uz + ZC * ux
SL = (along > 0) & (np.abs(across) <= A["slot_w"] / 2) & (YC >= A["slot_y"][0]) & (YC <= A["slot_y"][1])
S &= ~SL
nel = int(S.sum()); print("elements", nel, flush=True)
# nodes
def nid(i, j, k): return (i * (ny + 1) + j) * (nz + 1) + k
I, J, K = np.nonzero(S)
corners = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]   # (dx, dy, dz) in (x, y, z)
EN = np.stack([nid(I + c[0], J + c[1], K + c[2]) for c in corners], 1)
used, inv = np.unique(EN, return_inverse=True); EN = inv.reshape(EN.shape); nn = len(used)
ii = used // ((ny + 1) * (nz + 1)); rem = used % ((ny + 1) * (nz + 1)); jj = rem // (nz + 1); kk = rem % (nz + 1)
NP = np.c_[xs[0] + ii * h, ys[0] + jj * h, zs[0] + kk * h]
# element stiffness (8-node brick, 2x2x2 Gauss), isotropic
E, nu = A["E"], A["nu"]; lam = E * nu / ((1 + nu) * (1 - 2 * nu)); mu = E / (2 * (1 + nu))
D = np.zeros((6, 6)); D[:3, :3] = lam; D[np.arange(3), np.arange(3)] += 2 * mu; D[3, 3] = D[4, 4] = D[5, 5] = mu
nat = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float)
def Bmat(xi, et, ze):
    dN = np.array([[nat[a, 0] * (1 + et * nat[a, 1]) * (1 + ze * nat[a, 2]), nat[a, 1] * (1 + xi * nat[a, 0]) * (1 + ze * nat[a, 2]),
                    nat[a, 2] * (1 + xi * nat[a, 0]) * (1 + et * nat[a, 1])] for a in range(8)]) / 8.0 * (2.0 / h)
    Bm = np.zeros((6, 24))
    for a in range(8):
        dx, dy, dz = dN[a]
        Bm[0, 3 * a] = dx; Bm[1, 3 * a + 1] = dy; Bm[2, 3 * a + 2] = dz
        Bm[3, 3 * a] = dy; Bm[3, 3 * a + 1] = dx; Bm[4, 3 * a + 1] = dz; Bm[4, 3 * a + 2] = dy; Bm[5, 3 * a] = dz; Bm[5, 3 * a + 2] = dx
    return Bm
gp = 1 / math.sqrt(3); Ke = np.zeros((24, 24))
for xi in (-gp, gp):
    for et in (-gp, gp):
        for ze in (-gp, gp):
            Bm = Bmat(xi, et, ze); Ke += Bm.T @ D @ Bm * (h / 2) ** 3
B0 = Bmat(0, 0, 0)
dofs = (3 * EN[:, :, None] + np.arange(3)[None, None, :]).reshape(nel, 24)
rows = np.repeat(dofs, 24, axis=1).ravel(); cols = np.tile(dofs, (1, 24)).ravel(); vals = np.tile(Ke.ravel(), nel)
ndof = 3 * nn + 3
Kc = sp.csr_matrix((vals, (rows, cols)), shape=(ndof, ndof))
# contact nodes: nodes of solid voxels that touch a bore voxel
Bv = B & (YC >= A["y0"])
bi, bj, bk = np.nonzero(Bv)
bnodes = np.unique(np.concatenate([nid(bi + c[0], bj + c[1], bk + c[2]) for c in corners]))
pos = np.searchsorted(used, bnodes); ok = (pos < nn) & (used[np.minimum(pos, nn - 1)] == bnodes)
cn = pos[ok]; P = NP[cn]
px, pz = P[:, 0], P[:, 2]
if NF == 1:
    flat = (pz >= A["flat_z"] - h * 0.6) & (np.abs(px) < math.sqrt(max(A["bore_r"] ** 2 - A["flat_z"] ** 2, 0)) + 0.01)
    r_ = np.hypot(px, pz); nxn = np.where(flat, 0.0, px / np.maximum(r_, 1e-9)); nzn = np.where(flat, 1.0, pz / np.maximum(r_, 1e-9))
else:                                                     # the flat whose plane is nearest, else radial (the arcs)
    r_ = np.hypot(px, pz); nxn = px / np.maximum(r_, 1e-9); nzn = pz / np.maximum(r_, 1e-9); flat = np.zeros(len(px), bool); ONS = []
    for a_ in ANG:
        d_ = px * math.cos(a_) + pz * math.sin(a_)
        on = (d_ >= HF - h * 0.6) & (np.abs(-px * math.sin(a_) + pz * math.cos(a_)) <= math.sqrt(max(A["bore_r"] ** 2 - HF ** 2, 0)) + 0.01)
        nxn = np.where(on, math.cos(a_), nxn); nzn = np.where(on, math.sin(a_), nzn); flat |= on; ONS.append(on)
    if A.get("top_f"):
        on = (pz >= A["top_f"] - h * 0.6) & (np.abs(px) <= math.sqrt(max(A["bore_r"] ** 2 - A["top_f"] ** 2, 0)) + 0.01)
        nxn = np.where(on, 0.0, nxn); nzn = np.where(on, 1.0, nzn); flat |= on
# the coupler's own surface at that node: its flat sits gap under the bore's flat, its round gap inside the bore's round
gap = np.full(len(cn), A["gap"])
if A.get("dgap") and NF > 1:
    for on, g_ in zip(ONS, A["dgap"]): gap[on] += g_
kp = 30.0 * E * h
fixed = np.flatnonzero(NP[:, 0] >= A["fix_x"])
fixd = np.concatenate([3 * fixed, 3 * fixed + 1, 3 * fixed + 2])
free = np.setdiff1d(np.arange(ndof), fixd)
print("nodes", nn, "contact nodes", len(cn), "flat", int(flat.sum()), "free dofs", len(free), flush=True)
def solve(Tq):
    """the coupler free (tx, tz, theta) under the torque Tq; penalty contact with clearance, active set iterations"""
    active = np.ones(len(cn), bool); u = None
    for it in range(30):
        a_idx = np.flatnonzero(active); m = len(a_idx)
        r_ = np.repeat(np.arange(m), 5)
        cc = np.stack([3 * cn[a_idx], 3 * cn[a_idx] + 2, np.full(m, 3 * nn), np.full(m, 3 * nn + 1), np.full(m, 3 * nn + 2)], 1).ravel()
        vv = np.stack([-nxn[a_idx], -nzn[a_idx], nxn[a_idx], nzn[a_idx], -nxn[a_idx] * pz[a_idx] + nzn[a_idx] * px[a_idx]], 1).ravel()
        G = sp.csr_matrix((vv, (r_, cc)), shape=(m, ndof))
        Kt = (Kc + kp * (G.T @ G)).tocsr()
        f = kp * (G.T @ gap[a_idx]); f[3 * nn + 2] += Tq
        Kf = Kt[free][:, free].tocsr()
        if u is None:
            x = spl.spsolve(Kf.tocsc(), f[free])
        else:
            Md = spl.LinearOperator(Kf.shape, matvec=lambda v, d_=1.0 / Kf.diagonal(): d_ * v)
            x, info = spl.cg(Kf, f[free], x0=u[free], rtol=1e-10, maxiter=20000, M=Md)
            if info != 0: x = spl.spsolve(Kf.tocsc(), f[free])
        u = np.zeros(ndof); u[free] = x
        th = u[3 * nn + 2]
        rel = (nxn * (u[3 * nn] - th * pz - u[3 * cn]) + nzn * (u[3 * nn + 1] + th * px - u[3 * cn + 2])) - gap
        new = rel > 0
        if (new == active).all() or (it > 6 and int((new != active).sum()) <= 3): break
        active = new
    pen = np.where(rel > 0, rel, 0.0); F = kp * pen
    T = float(np.sum(F * (px * nzn - pz * nxn)))
    return u, T, active, F
t0 = time.time()
res = {}
for sense in (1, -1):
    u, T, act, F = solve(sense * A["T"]); th2 = u[3 * nn + 2]
    # stresses at element centres
    ue = u[dofs]; sig = ue @ (D @ B0).T
    sxx, syy, szz, sxy, syz, sxz = sig.T
    s_ = np.zeros((nel, 3, 3)); s_[:, 0, 0] = sxx; s_[:, 1, 1] = syy; s_[:, 2, 2] = szz; s_[:, 0, 1] = s_[:, 1, 0] = sxy; s_[:, 1, 2] = s_[:, 2, 1] = syz; s_[:, 0, 2] = s_[:, 2, 0] = sxz
    p1 = np.linalg.eigvalsh(s_)[:, -1]
    q = lambda a: (round(float(np.percentile(a, 99.5)), 1), round(float(a.max()), 1))
    lay_z = np.maximum(szz, 0) + 0 * szz; tau_z = np.hypot(sxz, syz)                         # print z up: across-layer tension and shear
    lay_y = np.maximum(syy, 0); tau_y = np.hypot(sxy, syz)                                  # print y up (on its side)
    ce = np.c_[xs[0] + (I + 0.5) * h, ys[0] + (J + 0.5) * h, zs[0] + (K + 0.5) * h]
    worst = ce[np.argmax(p1)]
    fl = F[flat].sum(); rn = F[~flat].sum()
    res["CCW (righting)" if sense > 0 else "CW"] = dict(T=round(T, 1), theta=round(th2, 5), p1=q(p1), across_z_tension=q(lay_z), across_z_shear=q(tau_z),
        across_y_tension=q(lay_y), across_y_shear=q(tau_y), worst_at=[round(float(v), 2) for v in worst], F_flat_N=round(float(fl), 1), F_round_N=round(float(rn), 1),
        contact_nodes=int(act.sum()), coupler_t=[round(float(u[3 * nn]), 4), round(float(u[3 * nn + 1]), 4)])
R_ = dict(what=__doc__.split("\n")[0], args={k: (list(A[k]) if isinstance(A[k], tuple) else A[k]) for k in ("nflat", "hex_f", "hex_rot", "top_f", "drive_deg", "dgap", "bore_r", "gap", "slot_deg", "slot_w", "slot_y", "y0", "y1", "R", "h", "T", "fix_x")},
          res=res, seconds=round(time.time() - t0))
os.makedirs(RES, exist_ok=True); json.dump(R_, open(os.path.join(RES, "legfe37.json"), "w"), indent=1)
print(json.dumps(R_, indent=1))
