"""The order and length of all shots of the project film. Only this file decides lengths. No Blender needed. python timeline.py prints the clock."""
FPS = 24
ORDER = [("sp1_wake", 7.0), ("sp2_made", 9.0), ("sp3_happy", 9.0), ("sp4_stuck", 7.0), ("sp5_alone", 10.0), ("sp6_dark", 7.0),
         ("pi1_stuck", 3.5), ("pi2_throw", 4.5), ("pi3_pull", 6.0), ("ca1_cart", 12.0),
         ("mo1_noair", 10.5), ("mo2_throw", 6.0), ("mo3_yank", 9.5), ("mo4_empty", 4.0),
         ("bu1_dart", 13.0), ("bu2_launcher", 11.0), ("bu3_drop", 6.0),
         ("ea1_stuck", 8.0), ("ea2_aim", 9.0), ("ea3_shot", 9.0), ("ea4_flight", 7.0), ("ea5_flip", 8.0), ("ea6_drill", 20.0), ("ea7_pull", 10.0), ("ea8_up", 5.0), ("ea9_home", 6.5),
         ("ma1_mars", 21.0), ("mo5_far", 23.0),
         ("en1_size", 14.0), ("en2_back", 6.0), ("en3_card", 6.0), ("en4_anchor", 10.0)]
SEC = dict(ORDER)
def pictures(k): return int(round(SEC[k] * FPS))
def start(k):
    n = 0
    for q, _ in ORDER:
        if q == k: return n / FPS
        n += pictures(q)
    raise KeyError(k)
if __name__ == "__main__":
    for k, s in ORDER: t = start(k); print("%d:%05.2f  %-14s %5.1f s  %4d pictures" % (t // 60, t % 60, k, s, pictures(k)))
    t = start(ORDER[-1][0]) + ORDER[-1][1]; print("%d:%05.2f  end" % (t // 60, t % 60))
