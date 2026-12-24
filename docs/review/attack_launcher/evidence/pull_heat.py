"""How warm does the wiper motor get in one pull of 3 or 10 minutes? The motor and heat model of docs/rover/sums/power.py, nothing new. Behind ../WHICH_BLACK_ANSWER.md.
   cd GrappStar; python3 -B docs/review/attack_launcher/evidence/pull_heat.py
Motor and heat numbers are GUESSED (never measured): heat stored 470 J/K and lost 0.25 W/K as in power.py, and a colder and a warmer guess beside it."""
import math, os, sys, types
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../.."); m = types.ModuleType("model"); m.H = R + "/docs/rover/sums"; sys.modules["model"] = m; sys.path.insert(0, m.H)          # model.py needs a mesh file that is not stored, power.py only its path
import power as P  # noqa: E402
GUESS = ((600, .40), (470, .25), (330, .15))
for nm, M in P.MOT.items():
    for T in (40, 50):
        t, e, q, i, v = P.wind(M, 2.2, T); h = q / t
        print(f"{nm}, {T} N: {i:.1f} A, {100 * v:.1f} cm/s (9 m of line in {9 / v / 60:.1f} min), heat {h:.0f} W;", "; ".join(f"{k} min: " + " / ".join(f"+{h / K * (1 - math.exp(-K * k * 60 / C)):.0f}" for C, K in GUESS) + " K" for k in (3, 10)))
    print(f"{nm}, five draws one after the other, no springs / three springs: +{5 * P.draw(M, 0)[2] / 470:.0f} / +{5 * P.draw(M, 3)[2] / 470:.0f} K")
