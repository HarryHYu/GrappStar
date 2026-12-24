"""Would a thin plain strip on the OUTSIDE of the closed cover show how warm the disc and the ring inside get? Model and guesses of plate_heat.py: cover 25.5 mm thick, metal warmed by the motor.
   cd GrappStar; kedge/.venv/bin/python -B docs/review/attack_launcher/evidence/strip_on_cover.py
Heat into the metal, W: all that goes into the motor and does not come out as work. Free 1.5 A at 12 V = 18 W; with springs 3 to 5 A (HOW_TO_BUILD_2, tests 4 and 5). A draw is about 80 s (BENCH_TEST B 3)."""
import plate_heat as H
for t, w, n in (("test 3, five draws with rubber bands", 20, 5), ("five shots, two springs", 43, 5), ("ten shots, three springs", 52, 10)):
    for nm, q in H.SETS.items():
        on = n * 80; o, b = H.through(dict(q, W=w), on, on + 5400)          # the draws one after the other, no rest: the warm side
        print(f"{t:38s} {nm:6s}: metal under the cover +{b[0]:3.0f}, outside of the cover at most +{b[1]:4.1f} (in the 90 minutes after)")
