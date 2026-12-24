"""How far do three springs throw, if the springs are another kind that still fits the maker's two limits (302 mm, 38.4 N)? The report says 4.4 to 5.2 m, and
no program of the project printed that. This one uses the project's own throw (base/physics/d51.py) with the opening force F0 at both ends of params SPRING F0_range."""
import os, sys  # noqa: E401
os.environ["GRAPPSTAR_BUILD"] = "D51"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "base", "physics"))
import d51  # noqa: E402
from dataclasses import replace  # noqa: E402
out = []
for f0 in d51._P.SPRING["F0_range"]:
    k = (38.4 - f0) / 302.0; p = d51.params(d51.PAD_N, 3); p.spring = replace(p.spring, f_init=f0, rate_n_mm=k); x = d51.shot(p, d51.PITCH, d51.PAD_N)[2]["range_m"]; out.append(x)
    print(f"opening force {f0} N, {k:.4f} N for each mm: {x:.2f} m")
print(f"three springs: {min(out):.1f} to {max(out):.1f} m")
