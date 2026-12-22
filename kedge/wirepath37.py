"""KEDGE v37 wire paths (round 5): thread every wire of the harness through the REAL free space between the printed parts, boards, cells
and motors, at the wire's own outside diameter, all of them together. wireroom37 only
compares areas at x stations: it could not see that deck 1's slots sat under the boards or that a drawn route ran through a cell.
  python3 wirepath37.py OUT PACK [--only 8,12]   -> OUT/wirepath.json, exit 1 if a wire does not get through
The wires share the space by negotiation (as circuit board routers do): first each takes its best way even through other wires, then the
price of a shared spot rises pass by pass until no two wires need the same one.
How: all parts (dart folded) go into a 0.35 mm grid (parity fill along x), the distance to the nearest part is taken at every point, and a
shortest path search (it likes room) runs from pad to pad through points where the wire fits (its insulation may squash 0.1 a side).
Wire outside diameters are silicone wire's (the thick case): 22 AWG 1.7, 24 AWG 1.6, 26 AWG 1.3, 28 AWG 1.2.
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
SQ, H = 0.10, 0.35
ORG = np.array([15.0, -14.0, -21.0]); NG = np.array([416, 81, 121], np.int64)          # x 15..160.3, |y| <= 14, z -21..21
SKIP = {"screws", "ballast", "tow_line", "antenna"}                                       # (the VTX antenna's cable is flexible: it goes last)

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
    def pt(self, i): return ORG + H * np.array(np.unravel_index(i, tuple(NG)))
    def ends(self, p, r, tol):
        """cells near the pad where the wire fits (within tol of the nearest one); and how near the nearest is"""
        lo = np.maximum(np.floor((np.array(p) - 4 - ORG) / H).astype(int), 0); hi = np.minimum(np.ceil((np.array(p) + 4 - ORG) / H).astype(int) + 1, NG)
        I = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3)
        dd = np.linalg.norm(ORG + H * I - np.array(p), axis=1); ok = self.d[I[:, 0], I[:, 1], I[:, 2]] >= r; I, dd = I[ok], dd[ok]
        if not len(I): return np.zeros(0, np.int64), 99.0
        k = dd <= dd.min() + tol
        return np.ravel_multi_index(I[k].T, tuple(NG)).astype(np.int64), float(dd.min())
    def route(self, pts, od, soft=None):
        """pad to pad (through any via points given between them); soft = the extra price of each cell (other wires)"""
        r = od / 2 - SQ; path = []; near = []
        sp = ptr(soft, ctypes.c_float) if soft is not None else ctypes.POINTER(ctypes.c_float)()
        for a, b in zip(pts[:-1], pts[1:]):
            s, na = self.ends(a, r, 0.3); t, nb = self.ends(b, r, 0.3); near += [na, nb]
            if path: s = np.array([path[-1]], np.int64)
            if not len(s) or not len(t): return None, near
            buf = np.zeros(20000, np.int64)
            n = C.route(ptr(self.d, ctypes.c_float), sp, ptr(NG, ctypes.c_int64), ctypes.c_float(r), ctypes.c_float(0.5), ctypes.c_float(1.5), ptr(s, ctypes.c_int64), ctypes.c_int64(len(s)),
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
        I, near = B.route(w["pads"], OD[w["g"]]); alone[w["n"]] = None if I is None else smooth_len(xyz(I))
        if I is None: print("wire %2d %-42s %-36s NO WAY even alone" % (w["n"], w["fr"][:42], w["to"][:36]), [round(k, 1) for k in near])
    N = int(np.prod(NG)); cnt = [np.zeros(N, np.float32) for _ in CLS]; hist = np.zeros(N, np.float32); st = {}; PI = {}; NR = {}
    go = [w for w in order if alone[w["n"]] is not None]; dead = [w["n"] for w in order if alone[w["n"]] is None]; pres = 0.6
    for it in range(int(os.environ.get("PASSES", "60"))):
        for w in go:
            n, k = w["n"], CLS.index(OD[w["g"]])
            if it and n not in redo: continue
            if n in st:
                for q in range(len(CLS)): cnt[q][st[n][q]] -= 1
            PI[n], NR[n] = B.route(w["pads"], OD[w["g"]], pres * cnt[k] + hist)
            st[n] = stamp(xyz(PI[n]), OD[w["g"]])
            for q in range(len(CLS)): cnt[q][st[n][q]] += 1
        bad = []; redo = set()
        for w in go:
            n, k = w["n"], CLS.index(OD[w["g"]]); P = xyz(PI[n]); m = PI[n][middle(P)]; own = np.isin(m, st[n][k]).astype(int); c = m[(cnt[k][m] - own) > 0.5]
            if len(c): bad.append(n); hist[np.unique(c)] += 0.6
        redo = set(bad); pres *= 1.25
        key = (len(bad), sum(smooth_len(xyz(PI[w["n"]])) for w in go))
        if best is None or key < best[0]:
            best = (key, [dict(n=w["n"], ok=w["n"] not in bad, length=round(smooth_len(xyz(PI[w["n"]])), 1), alone=round(alone[w["n"]], 1), cut=w["len"], slack=round(w["len"] - 20 - smooth_len(xyz(PI[w["n"]])), 1),
                               near=[round(k, 1) for k in NR[w["n"]]], path=[[round(float(t), 1) for t in q] for q in xyz(PI[w["n"]])[::4]]) for w in go]
                    + [dict(n=n, ok=False, near=[]) for n in dead], sorted(bad + dead))
        print("pass %d: %d of %d clear of each other, still sharing %s" % (it + 1, len(W) - len(bad) - len(dead), len(W), sorted(bad)), flush=True)
        if not bad: break
        if it % 6 == 5: redo = {w["n"] for w in go}                                       # now and then everybody moves
    _, rows, bad = best; inf = {w["n"]: w for w in W}
    for r in sorted(rows, key=lambda r: r["n"]):
        w = inf[r["n"]]; print("wire %2d %-40s %-34s " % (w["n"], w["fr"][:40], w["to"][:34]) + ("%4.0f mm (alone %4.0f), cut %3d, ends %s" % (r["length"], r["alone"], r["cut"], r["near"]) if r["ok"] else "NO ROOM %s" % r["near"]))
    short = [r["n"] for r in rows if r["ok"] and r["slack"] < 0]
    # (a wire that came out longer than its first estimate is no fault: wires37.py, run again after this, cuts every wire to its measured path)
    json.dump(dict(ok=not bad, blocked=bad, short=short, od=OD, wires=sorted(rows, key=lambda r: r["n"])), open(f"{OUT}/wirepath.json", "w"))
    print("WIRE PATHS", ("OK: every wire gets through at its own thickness, all %d at once" % len(rows)) if not bad else "NOT OK: blocked %s" % bad,
          "(first estimate too short, now cut to the measured path: %s)" % short if short else ""); sys.exit(bool(bad))
