"""Second, independent program for "which way", written only from RULES.md."""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T = np.genfromtxt(os.path.join(HERE, "places_main.csv"), delimiter=",", names=True, deletechars="")
N = 1_000_000          # the rules say 100,000; more only makes the last digit steadier
G = 9.81


def run(kg, seed=1):
    r = np.random.default_rng(seed)
    def scatter(s, *shape):
        return np.exp(s * r.standard_normal(shape or N))

    # the place
    push = r.uniform(0.09, 0.35, N)
    drag = r.uniform(np.maximum(0.12, push), 0.97)
    need = drag - push
    row = r.integers(0, len(T), N)
    scoop = np.where(r.random(N) < 0.15, 3.0, 30.0 * scatter(0.40))
    letter = r.random(N) < 0.5

    # test 1: first hour, small screw by hand, long point; three pulls, then ten
    if kg <= 3:
        hold = T["long_hand" + {2: "0.6", 3: "0.9"}[kg] + "kg"][row]
        wanted = {2: 17.7, 3: 24.5}[kg]
        three = ((hold * scatter(0.30, 3, N)) >= wanted).sum(0) >= 2
        ten = ((hold * scatter(0.30, 10, N)) >= wanted).sum(0) >= 8
        screw_ok = three & ten
    else:
        screw_ok = np.zeros(N, bool)

    # test 2: wheels
    door = 0.49 if kg <= 3 else 25.0 / 1.5 / G / (kg + 0.45)
    free = drag * scatter(0.20) * scatter(0.30 / 8**0.5)
    turned = need * scatter(0.20) * scatter(0.30 / 8**0.5) + 0.05 * r.standard_normal(N)
    stop = (free > door) & (turned > door)

    # test 3: scoop
    scoop_ok = np.median(1.7 * scoop * scatter(0.30, 5, N), axis=0) * scatter(0.20) >= 43.0

    # ends
    screw = ~stop & screw_ok
    thrown = ~stop & ~screw_ok & scoop_ok & letter
    laid = ~stop & ~screw_ok & scoop_ok & ~letter
    none = ~(screw | thrown | laid)

    # truth
    f_screw, f_scoop = need * G * (kg + 0.45), need * G * (kg + 0.87)
    t_screw = (f_screw <= T["long_rover%d" % kg][row]) & (f_screw <= 21.0)
    t_scoop = (f_scoop <= scoop) & (f_scoop <= 30.0)
    missed = none & (t_screw | t_scoop)
    return [100 * x.mean() for x in (screw, thrown, laid, none, t_screw, t_scoop, missed)]


if __name__ == "__main__":
    print("shares in % of all places")
    print("  kg  screw thrown   laid   none | true: screw scoop")
    for kg in (2, 3, 5, 10, 20):
        x = run(kg)
        print("%4d %6.1f %6.1f %6.1f %6.1f | %11.1f %5.1f" % (kg, *x[:6]))
        if kg == 3:
            three = x
    print("3 kg: 'no machine' although screw or scoop was strong enough: "
          "%.1f of 100 places = %.0f of 100 'no machine' ends" % (three[6], 100 * three[6] / three[3]))
