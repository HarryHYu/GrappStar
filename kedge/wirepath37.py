"""KEDGE v37 wire paths (round 5): thread every wire of the harness through the REAL free space between the printed parts, boards, cells
and motors, at the wire's own outside diameter, all of them together. wireroom37 only
compares areas at x stations: it could not see that deck 1's slots sat under the boards or that a drawn route ran through a cell.
  python3 wirepath37.py OUT PACK [--only 8,12]   -> OUT/wirepath.json, exit 1 if a wire does not get through
The wires are laid one after the other along the walls, each past the ones already there; a wire that finds no way left is laid first the next time.
When all are through, up to 7 more rounds (env MORE) put the wire with the longest way round first; the shortest whole harness is kept.
How: all parts (dart folded) go into a 0.25 mm grid (parity fill along x), the distance to the nearest part is taken at every point, and a
shortest path search (it likes room) runs from pad to pad through points where the wire fits (its insulation may squash 0.1 a side).
Wire outside diameters are silicone wire's (the thick case): 22 AWG 1.7, 24 AWG 1.6, 26 AWG 1.3, 28 AWG 1.2.
Round 7: each wire only through the places a hand can lay it in the run sheet's order (way(), from wires37.py's WAY).
'near' = how far the wire's end stands from the pad's centre (a joint lies flat on the board: up to about 2 is a soldered end)."""
import sys, os, json, math, ctypes, subprocess, tempfile, hashlib
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"""
#include <vector>
#include <queue>
#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" {
// parity fill along x of a closed mesh into the grid (id where inside)
void fill(const double*v,const int64_t*f,int64_t nf,const double*o,double h,const int64_t*n,uint8_t*g,uint8_t id){
  int64_t nx=n[0],ny=n[1],nz=n[2]; std::vector<std::vector<double>> X(ny*nz);
  for(int64_t t=0;t<nf;t++){ const double*a=v+3*f[3*t],*b=v+3*f[3*t+1],*c=v+3*f[3*t+2];
    double y0=std::min({a[1],b[1],c[1]}),y1=std::max({a[1],b[1],c[1]}),z0=std::min({a[2],b[2],c[2]}),z1=std::max({a[2],b[2],c[2]});
    int64_t j0=std::max<int64_t>(0,(int64_t)std::ceil((y0-o[1])/h)),j1=std::min<int64_t>(ny-1,(int64_t)std::floor((y1-o[1])/h));
    int64_t k0=std::max<int64_t>(0,(int64_t)std::ceil((z0-o[2])/h)),k1=std::min<int64_t>(nz-1,(int64_t)std::floor((z1-o[2])/h));
    double d=(b[1]-a[1])*(c[2]-a[2])-(c[1]-a[1])*(b[2]-a[2]); if(d==0) continue;
    for(int64_t j=j0;j<=j1;j++)for(int64_t k=k0;k<=k1;k++){ double y=o[1]+j*h,z=o[2]+k*h;
      double u=((y-a[1])*(c[2]-a[2])-(c[1]-a[1])*(z-a[2]))/d,w=((b[1]-a[1])*(z-a[2])-(y-a[1])*(b[2]-a[2]))/d;
      if(u<0||w<0||u+w>1) continue; X[j*nz+k].push_back(a[0]+u*(b[0]-a[0])+w*(c[0]-a[0])); } }
  for(int64_t j=0;j<ny;j++)for(int64_t k=0;k<nz;k++){ auto&q=X[j*nz+k]; if(q.size()<2) continue; std::sort(q.begin(),q.end());
    for(size_t i=0;i+1<q.size();i+=2){ int64_t i0=std::max<int64_t>(0,(int64_t)std::ceil((q[i]-o[0])/h)),i1=std::min<int64_t>(nx-1,(int64_t)std::floor((q[i+1]-o[0])/h));
      for(int64_t p=i0;p<=i1;p++) g[(p*ny+j)*nz+k]=id; } } }
// Dijkstra (26 neighbours) over cells with d>=r; the step cost grows where the clearance is under r+m, and by soft (other wires). returns the path's length in cells
int64_t route(const float*d,const float*soft,const int64_t*n,float r,float m,float k,const int64_t*s,int64_t ns,const int64_t*t,int64_t nt,int64_t*out,int64_t cap){
  int64_t nx=n[0],ny=n[1],nz=n[2],N=nx*ny*nz; std::vector<float> D(N,1e30f); std::vector<int32_t> P(N,-1); std::vector<uint8_t> T(N,0);
  for(int64_t i=0;i<nt;i++) T[t[i]]=1; typedef std::pair<float,int64_t> E; std::priority_queue<E,std::vector<E>,std::greater<E>> Q;
  for(int64_t i=0;i<ns;i++){ D[s[i]]=0; Q.push({0,s[i]}); }
  while(!Q.empty()){ auto e=Q.top(); Q.pop(); int64_t c=e.second; if(e.first>D[c]) continue;
    if(T[c]){ int64_t L=0; for(int64_t q=c;q>=0&&L<cap;q=P[q]) out[L++]=q; return L; }
    int64_t z=c%nz,y=(c/nz)%ny,x=c/(ny*nz);
    for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int g=-1;g<=1;g++){ if(!a&&!b&&!g) continue; int64_t X=x+a,Y=y+b,Z=z+g;
      if(X<0||Y<0||Z<0||X>=nx||Y>=ny||Z>=nz) continue; int64_t q=(X*ny+Y)*nz+Z; if(d[q]<r) continue;
      float w=std::sqrt((float)(a*a+b*b+g*g)); float cl=d[q]-r; if(cl<m) w*=1+k*(m-cl)/m; if(soft) w*=1+soft[q]; float nd=e.first+w; if(nd<D[q]){ D[q]=nd; P[q]=(int32_t)c; Q.push({nd,q}); } } }
  return 0; }
}
"""
def lib():
    so = os.path.join(tempfile.gettempdir(), "wirepath_%s.so" % hashlib.md5(SRC.encode()).hexdigest()[:10])
    if not os.path.exists(so):
        with tempfile.NamedTemporaryFile("w", suffix=".cpp", delete=False) as f: f.write(SRC)
        subprocess.run(["g++", "-O2", "-shared", "-fPIC", "-o", so, f.name], check=True)
    return ctypes.CDLL(so)
C = lib(); C.route.restype = ctypes.c_int64
ptr = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t))
OD = {"22 AWG": 1.7, "24 AWG": 1.6, "26 AWG": 1.3, "28 AWG": 1.2}
SQ, H = 0.10, float(os.environ.get("WP_H", "0.25"))                                              # (round 7: 0.25; the 0.35 grid lost a wire's width beside the MP1584)
ZW, ZC = 13.3, 15.3                                                                                 # no wire's middle higher than this over the decks (the boards end at 12.7 to 13.7)
ORG = np.array([15.0, -14.0, -21.0]); NG = np.ceil(np.array([145.6, 28.35, 42.35]) / H).astype(np.int64)          # x 15..160.3, |y| <= 14, z -21..21
SKIP = {"screws", "ballast", "tow_line", "antenna", "camera_dummy"}                                       # (the VTX antenna's cable is flexible: it goes last)

# the boards are whole boxes in the CAD (safe for the fit checks). For the wires the real shape counts: free above the rows of pads and
# between the plugs (measurements.pdf photos: pads along both long edges, the white plugs at the two ends of INA219 and BNO085, the
# MP1584's pads at its two ends, the DRV8833's chip in its middle). (part, x0, x1, y0, y1, z above the board's underside where it is free)
RELIEF = [("ina219", 0, 25.7, 7.2, 11, 1.7), ("ina219", 0, 25.7, -11, -7.2, 1.7), ("ina219", 6.4, 19.3, -11, 11, 3.0),
          ("bno085", 0, 25.8, 8.0, 12, 1.7), ("bno085", 0, 25.8, -12, -8.0, 1.7), ("bno085", 6.4, 19.3, -12, 12, 3.0),
          ("mp1584", 0, 2.8, -9, 9, 1.3), ("mp1584", 19.4, 22.3, -9, 9, 1.3),
          ("drv8833_1", 0, 20.4, 3.9, 7, 1.7), ("drv8833_1", 0, 20.4, -7, -3.9, 1.7), ("drv8833_2", 0, 20.4, 3.9, 7, 1.7), ("drv8833_2", 0, 20.4, -7, -3.9, 1.7)]
class Bay:
    def __init__(self, out):
        self.J = json.load(open(f"{out}/parts.json")); self.g = np.zeros(tuple(NG), np.uint8); self.names = [""]
        for p in self.J["parts"]:
            nm = p["name"]
            if nm in SKIP or nm.startswith("drill_lead"): continue
            z = np.load(f"{out}/{nm}.npz"); v = z["v"].astype(float); q = p
            while q is not None:                                                             # (folded: every joint at 0 deg)
                v = v + np.array(q.get("pos") or (0, 0, 0), float); q = next((k for k in self.J["parts"] if k["name"] == q.get("parent")), None)
            self.names.append(nm); self.put(v, z["f"], len(self.names) - 1)
        for nm, a, b, c, e, h in RELIEF:
            i = self.names.index(nm); I = np.argwhere(self.g == i); x0, z0 = ORG[0] + H * I[:, 0].min(), ORG[2] + H * I[:, 2].min()
            P = ORG + H * I; k = (P[:, 0] >= x0 + a) & (P[:, 0] <= x0 + b) & (P[:, 1] >= c) & (P[:, 1] <= e) & (P[:, 2] >= z0 + h); self.g[I[k, 0], I[k, 1], I[k, 2]] = 0
        self.dist()
    def put(self, v, f, i):
        v = np.ascontiguousarray(v + 1e-4 * np.array([1.0, 1.37, 1.71])); f = np.ascontiguousarray(f.astype(np.int64)); o = ORG.copy()
        C.fill(ptr(v, ctypes.c_double), ptr(f, ctypes.c_int64), ctypes.c_int64(len(f)), ptr(o, ctypes.c_double), ctypes.c_double(H), ptr(NG, ctypes.c_int64), ptr(self.g, ctypes.c_uint8), ctypes.c_uint8(i))
    def dist(self): self.d = (ndimage.distance_transform_edt(self.g == 0, sampling=H) - H / 2).astype(np.float32)
    def way(self, w):
        """the free-space map this wire may use: closed where a hand cannot lay it (its "way" in wires37.py; the decks slide in from the tail
        already wired, deck 2 from x 58.4, deck 1 from 59.0, both ending at 154.0 to 154.4 beside the tail cover's gap)"""
        if not hasattr(self, "_w"): self._w = {}
        k = w.get("way", "bench")
        k0 = k; k = k0 + ("_L" if w["n"] in (45, 46, 41, 42) else "_R" if w["n"] in (43, 44, 39, 40) else "")
        if k not in self._w:
            key, k = k, k0; d = self.d.copy(); x, y, z = (ORG[i] + H * np.arange(NG[i]) for i in range(3)); u = self.J["P"]["DECK1"] - 1.2; t = self.J["P"]["DECK2"]
            dk = (x > 58.4); mid = (z > u - 0.1) & (z < t)                                           # inside the decks' length; from deck 1's underside to deck 2's top
            def shut(a, b): d[np.ix_(a, np.ones(len(y), bool), b)] = -1.0
            if k == "low": shut(dk, z > u - 0.1)
            elif k == "front": shut(dk, mid)
            elif k == "tail": shut(x < 153.9, mid); shut(x < 100.0, z > -30)
            elif k == "drill": shut(x > 0, z < t)
            elif k == "bench": shut(x < 58.9, z > -30); shut(x > 154.2, z > -30); shut(x > 0, z < u)
            elif k == "cam": shut(dk, z < u); shut(dk, z > t - 1.2)
            if k != "low" and k != "cam":                                                          # under the top cover's hooks (it slides on over them); between the hooks up to ZC
                d[np.ix_(x > 63.0, np.abs(y) > 7.4, z > ZW)] = -1.0; shut(x > 63.0, z > ZC)
            if k in ("front", "drill"):                                                           # past the MP1584 each pair stays on its own side
                s_ = -1 if w["n"] in (39, 40, 43, 44) else 1                       # (six strands do not fit on one side: the leg motor's two cross in front of deck 2 to the left)
                if w["n"] not in (8, 12): d[np.ix_((x > 59.6) & (x < 82.0), y * s_ < 5.0, z > t)] = -1.0
            self._w[key] = d; k = key
        return self._w[k]
    def pt(self, i): return ORG + H * np.array(np.unravel_index(i, tuple(NG)))
    def ends(self, p, r, tol, d=None):
        """cells near the pad where the wire fits (within tol of the nearest one); and how near the nearest is"""
        lo = np.maximum(np.floor((np.array(p) - 4 - ORG) / H).astype(int), 0); hi = np.minimum(np.ceil((np.array(p) + 4 - ORG) / H).astype(int) + 1, NG)
        I = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3)
        dd = np.linalg.norm(ORG + H * I - np.array(p), axis=1); ok = (self.d if d is None else d)[I[:, 0], I[:, 1], I[:, 2]] >= r; I, dd = I[ok], dd[ok]
        if not len(I): return np.zeros(0, np.int64), 99.0
        k = dd <= dd.min() + tol
        return np.ravel_multi_index(I[k].T, tuple(NG)).astype(np.int64), float(dd.min())
    def route(self, pts, od, soft=None, d=None, hug=False):
        """pad to pad (through any via points given between them); soft = the extra price of each cell (other wires)"""
        r = od / 2 - SQ; path = []; near = []; d = self.d if d is None else d
        # hug (round 7): among other wires lie along the walls, as a hand lays them (a wire down the middle of a gap wastes both sides of it)
        if hug: soft = (np.clip(self.d.ravel() - r, 0, 1.2) * 0.35).astype(np.float32) + (0 if soft is None else soft)
        sp = ptr(soft, ctypes.c_float) if soft is not None else ctypes.POINTER(ctypes.c_float)()
        for a, b in zip(pts[:-1], pts[1:]):
            s, na = self.ends(a, r, 0.3, d); t, nb = self.ends(b, r, 0.3, d); near += [na, nb]
            if path: s = np.array([path[-1]], np.int64)
            if not len(s) or not len(t): return None, near
            buf = np.zeros(20000, np.int64)
            n = C.route(ptr(d, ctypes.c_float), sp, ptr(NG, ctypes.c_int64), ctypes.c_float(r), ctypes.c_float(0.02 if hug else 0.5), ctypes.c_float(1.5), ptr(s, ctypes.c_int64), ctypes.c_int64(len(s)),
                        ptr(t, ctypes.c_int64), ctypes.c_int64(len(t)), ptr(buf, ctypes.c_int64), ctypes.c_int64(len(buf)))
            if n == 0: return None, near
            path += list(buf[:n][::-1])
        return np.array(path, np.int64), near
def xyz(idx): return ORG + H * np.stack(np.unravel_index(idx, tuple(NG)), 1)
def middle(P, free_ends=2.5):
    """the path without its last 2.5 mm at each end (joints share pads)"""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return (s > free_ends) & (s < s[-1] - free_ends)
CLS = sorted(set(OD.values()))
def stamp(P, od):
    """for each wire size: the cells whose centre a wire of that size may not use beside this one (insulation on insulation, both squash)"""
    P = P[middle(P)]
    if not len(P): return [np.zeros(0, np.int64)] * len(CLS)
    I = np.round((P - ORG) / H).astype(int); m = int(math.ceil(1.7 / H)) + 1; lo = np.maximum(I.min(0) - m, 0); hi = np.minimum(I.max(0) + m + 1, NG)
    g = np.ones(tuple(hi - lo), bool); J = I - lo; g[J[:, 0], J[:, 1], J[:, 2]] = False; e = ndimage.distance_transform_edt(g, sampling=H); out = []
    for c in CLS:
        K = np.argwhere(e < od / 2 + c / 2 - 2 * SQ - 1e-6) + lo; out.append(np.ravel_multi_index(K.T, tuple(NG)).astype(np.int64))
    return out
def smooth_len(P):
    """length of the path with the grid's stair steps pulled out (a running mean over 2.5 mm)"""
    if len(P) < 3: return float(np.linalg.norm(P[-1] - P[0]))
    n = 7; Q = np.pad(P, ((n // 2, n // 2), (0, 0)), mode="edge"); Q = np.stack([np.convolve(Q[:, i], np.ones(n) / n, "valid") for i in range(3)], 1); Q[0], Q[-1] = P[0], P[-1]
    return float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
if __name__ == "__main__":
    OUT, PK = sys.argv[1], sys.argv[2]; W = json.load(open(f"{PK}/wires.json"))["wires"]
    only = [int(k) for k in sys.argv[sys.argv.index("--only") + 1].split(",")] if "--only" in sys.argv else None
    W = [w for w in W if "pads" in w and (not only or w["n"] in only)]; B = Bay(OUT); d0 = B.d.copy(); order = sorted(W, key=lambda w: (-OD[w["g"]], -w["len"])); best = None
    # each wire alone first (the parts only): is there a way at all
    alone = {}
    for w in W:
        I, near = B.route(w["pads"], OD[w["g"]], d=B.way(w)); alone[w["n"]] = None if I is None else smooth_len(xyz(I))
        if I is None: print("wire %2d %-42s %-36s NO WAY even alone" % (w["n"], w["fr"][:42], w["to"][:36]), [round(k, 1) for k in near])
    # round 7: laid one after the other, as a hand does: each wire takes the best way that is left, along the walls (hug) and off the pads of the
    # wires still to come; when one finds none, it goes to the front of the queue and all start again (the wires that need the narrow places
    # end up laid first). Up to round 6 all were pushed about at once (negotiation): with each wire kept to its real way that did not settle
    N = int(np.prod(NG)); go = [w for w in order if alone[w["n"]] is not None]; dead = [w["n"] for w in order if alone[w["n"]] is None]; byn = {w["n"]: w for w in go}
    padc = np.zeros(N, np.float32); X_ = {}
    for w in go:                                                                              # dearer near any pad (within 1.8), so nobody lies across one
        for e_ in (w["pads"][0], w["pads"][-1]):
            lo_ = np.maximum(((np.array(e_) - 3.0 - ORG) / H).astype(int), 0); hi_ = np.minimum(((np.array(e_) + 3.0 - ORG) / H).astype(int) + 1, NG)
            g_ = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo_, hi_)], indexing="ij"), -1).reshape(-1, 3); r_ = np.linalg.norm(ORG + H * g_ - np.array(e_), axis=1); i_ = np.ravel_multi_index(g_.T, tuple(NG))
            padc[i_[r_ < 1.8]] = 3.0; X_.setdefault(w["n"], []).append(i_[r_ < 2.4])
    que = [n for n in (39, 40, 41, 42, 8, 43, 44, 45, 46, 12, 20, 21, 22, 9) if n in byn] + [w["n"] for w in go if w["n"] not in (39, 40, 41, 42, 8, 43, 44, 45, 46, 12, 20, 21, 22, 9)]
    tried = []; MORE = int(os.environ.get("MORE", "7"))
    for it in range(int(os.environ.get("PASSES", "60"))):
        full = [np.zeros(N, bool) for _ in CLS]; PI = {}; NR = {}; bad = []
        for n in que:
            w = byn[n]; k = CLS.index(OD[w["g"]]); m = full[k].copy()
            for i_ in X_[n]: m[i_] = False                                                    # (joints share pads: the last 2.4 mm are free)
            D1 = np.where(m.reshape(tuple(NG)), np.float32(-1.0), B.way(w)); I, nr = B.route(w["pads"], OD[w["g"]], padc, D1, True)
            if I is None: bad.append(n); continue
            PI[n], NR[n] = I, nr
            for q, S_ in enumerate(stamp(xyz(I), OD[w["g"]])): full[q][S_] = True
        key = (len(bad), sum(smooth_len(xyz(I)) for I in PI.values()))
        if best is None or key < best[0]:
            best = (key, [dict(n=n, ok=True, length=round(smooth_len(xyz(PI[n])), 1), alone=round(alone[n], 1), cut=byn[n]["len"], slack=round(byn[n]["len"] - 20 - smooth_len(xyz(PI[n])), 1),
                               near=[round(k, 1) for k in NR[n]], path=[[round(float(t), 1) for t in q] for q in xyz(PI[n])[::4]]) for n in PI]
                    + [dict(n=n, ok=False, near=[]) for n in dead + bad], sorted(bad + dead))
        print("round %d: %d of %d laid, %.0f mm together, no way left for %s" % (it + 1, len(PI), len(W), key[1], bad), flush=True)
        if bad: que = bad + [n for n in que if n not in bad]; continue
        # 24 Dec: all through; now a few more rounds: the wire with the longest way round (against its way alone) goes first; the shortest whole harness counts
        ex = {n: smooth_len(xyz(PI[n])) - alone[n] for n in PI if n not in tried}; far = max(ex, key=ex.get, default=None)
        if far is None or ex[far] < 6.0 or len(tried) >= MORE: break
        tried.append(far); que = [far] + [n for n in que if n != far]
    _, rows, bad = best; inf = {w["n"]: w for w in W}
    for r in sorted(rows, key=lambda r: r["n"]):
        w = inf[r["n"]]; print("wire %2d %-40s %-34s " % (w["n"], w["fr"][:40], w["to"][:34]) + ("%4.0f mm (alone %4.0f), cut %3d, ends %s" % (r["length"], r["alone"], r["cut"], r["near"]) if r["ok"] else "NO ROOM %s" % r["near"]))
    short = [r["n"] for r in rows if r["ok"] and r["slack"] < 0]
    # (a wire that came out longer than its first estimate is no fault: wires37.py, run again after this, cuts every wire to its measured path)
    json.dump(dict(ok=not bad, blocked=bad, short=short, od=OD, wires=sorted(rows, key=lambda r: r["n"])), open(f"{OUT}/wirepath.json", "w"))
    print("WIRE PATHS", ("OK: every wire gets through at its own thickness, all %d at once" % len(rows)) if not bad else "NOT OK: blocked %s" % bad,
          "(first estimate too short, now cut to the measured path: %s)" % short if short else ""); sys.exit(bool(bad))
