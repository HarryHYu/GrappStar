"""All runs of method (b), four at a time, about 90 minutes on 4 cores: g++ -O3 -march=native -ffast-math -o mpm mpm.cpp, then python runs.py. Finished ones are left alone.
rake 120 and 135 are the published blades of 60 and 45 degrees: the top leans back, the soil slides up."""
import subprocess, os, concurrent.futures as cf
S = {"loose": "c=0 phi=32 gam=15.2", "firm": "c=0.15 phi=37.5 gam=16.4", "damp": "c=1.25 phi=35 gam=17", "bed": "c=2 phi=28 gam=12.5", "loam": "c=5 phi=30 gam=16"}
J = [(f"dart_{k}_r6", f"{v} rope=6") for k, v in S.items()]
J += [(f"dart_{k}_r{a}", f"{S[k]} rope={a}") for a in (30, 0, 15) for k in ("loose", "loam", "damp")]
J += [(f"c_{c:g}", f"c={c} phi=30 gam=16 rope=6") for c in (1, 2.5, 8, 12, .4, 20)]
J += [("chk_loam_dx5", S["loam"] + " dx=5"), ("chk_loose_dx5", S["loose"] + " dx=5"), ("chk_loam_dx3", S["loam"] + " dx=3"), ("chk_loose_dx3", S["loose"] + " dx=3"), ("chk_loam_mu2", S["loam"] + " mu=.2"), ("chk_loam_mu5", S["loam"] + " mu=.55"), ("chk_loam_phi27", "c=5 phi=27 gam=16"), ("chk_loam_phi33", "c=5 phi=33 gam=16"),
      ("chk_loam_E3", S["loam"] + " E=6"), ("chk_loam_slow", S["loam"] + " v=.05"), ("chk_loose_slow", S["loose"] + " v=.05"), ("chk_loose_E", S["loose"] + " E=6"), ("wet_g13", "c=2.5 phi=30 gam=13"), ("wet_g19", "c=2.5 phi=30 gam=19"), ("chk_loam_K0", S["loam"] + " K0=1")]
J += [("lug_10", "kind=1 w=30 d=10 c=0 phi=38 gam=14.5 dx=2 way=10"), ("lug_20", "kind=1 w=30 d=20 c=0 phi=38 gam=14.5 dx=2 way=10"), ("lug_30", "kind=1 w=30 d=30 c=0 phi=38 gam=14.5 dx=3 way=12"), ("lug_40", "kind=1 w=30 d=40 c=0 phi=38 gam=14.5 dx=3 way=12"), ("chi_60", "kind=1 w=50 d=100 rake=120 c=10 phi=30 gam=15 mu=0 dx=7 way=22"), ("chi_45", "kind=1 w=50 d=100 rake=135 c=10 phi=30 gam=15 mu=0 dx=7 way=22"), ("chi_90_fine", "kind=1 w=50 d=100 c=10 phi=30 gam=15 mu=0 dx=5 way=18")]
K = [(f"tilt{t}_{k}", f"{S[k]} tilt={t} way=42") for t in (10, 16, 5) for k in ("loam", "bed", "damp")] + [("ring_loam", S["loam"] + " ring=.5"), ("ring_bed", S["bed"] + " ring=.5")]
J = J[:14] + K[:7] + K[9:] + J[14:20] + K[7:9] + J[20:]
def go(j):
    f = f"out/{j[0]}.json"
    if os.path.exists(f) and os.path.getsize(f) > 50: return
    a = j[1].split(); a += [] if "way=" in j[1] else ["way=18"]; a += [] if "v=" in j[1] else ["v=.1"]
    with open(f + ".tmp", "w") as o: subprocess.run(["./mpm", *a, "every=0"], stdout=o, stderr=subprocess.DEVNULL)
    os.replace(f + ".tmp", f); print(j[0], flush=True)
J += [(f"wall_phi{p}", f"kind=1 plane=1 d=100 c=10 phi={p} gam=15 mu=0 dx=6 way=16") for p in (5, 20, 38)] + [("wall_c0", "kind=1 plane=1 d=100 c=0 phi=30 gam=15 mu=0 dx=5 way=16"), ("wall_c10", "kind=1 plane=1 d=100 c=10 phi=30 gam=15 mu=0 dx=5 way=16")]
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as x: list(x.map(go, J))
    print("ALL DONE")
