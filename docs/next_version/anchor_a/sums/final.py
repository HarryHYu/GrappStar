"""Results for the two drawn heads. python final.py part"""
import sys; from from_cad import *
J = []
for h in ("wide", "firm"):
    for n, k in (("point and eye, 60 cm", {}), ("point and eye, 30 cm", dict(D=.3)), ("point and eye, 100 cm", dict(D=1.0)), ("lying flat on the fluke, 60 cm", dict(pose="flat")), ("line 10 deg", dict(line0=10)), ("line 20 deg", dict(line0=20)), ("line 45 deg", dict(line0=45))): J.append((h, {}, n, k))
if __name__ == "__main__":
    for i, (h, kk, n, k) in enumerate(J):
        if i % 4 == int(sys.argv[1]): a, t = anchor(head(h, **kk)); print(f"{h} {kk or ''} {n} ({t*1000:.0f} g)\n     ", txt(cases(a, **k)), flush=True)
