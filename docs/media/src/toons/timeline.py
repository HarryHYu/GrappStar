"""The order and length of all shots of the project film. Only this file decides lengths. No Blender needed. python timeline.py prints the clock."""
FPS = 24
# second version (27 Dec 2026, after the student had seen the first): a letter b in a name = made new. SHOTLIST2.md says what happens in it
ORDER = [("in1_wipe", 5.25),                                  # seventh version: black, the Martian wipes it off the camera, the main tune
         ("sp2b_made", 6.0), ("sp1b_wake", 5.5), ("sp3b_happy", 5.75), ("sp4b_stuck", 4.0), ("sp5b_alone", 5.0), ("sp7b_still", 5.0),      # fourth version (SHOTLIST4.md): the start in half the time, in the order in which it happened
         ("pi1b_stuck", 5.5), ("pi2_throw", 4.5), ("pi3_pull", 6.0), ("ca1_cart", 12.0),
         ("mo1b_noair", 4.5), ("mo2_throw", 6.0), ("mo3c_yank", 11.0), ("mo4c_orbit", 5.0), ("mo4_empty", 4.5),
         ("bu0c_rise", 4.5), ("bu1c_dart", 17.0), ("bu2c_launcher", 17.25), ("bu3c_drop", 53 / 24), ("bu4_title", 274 / 24), ("tr1_dive", 3.0),      # on the beat of the song: beat.py, SHOTLIST3.md
         ("ea1b_stuck", 8.0), ("ea2b_scan", 11.0), ("ea3b_shot", 9.0), ("ea4b_flight", 16.0), ("ea5b_flip", 8.0), ("ea6_drill", 20.0), ("ea7b_pull", 10.0), ("ea8_up", 5.0), ("ea9b_home", 6.5),
         ("ma1b_mars", 14.0), ("mo5b_far", 10.0), ("mo6b_whack", 13.0),
         ("en1_size", 14.0), ("en5_uses", 7.0), ("en6_wall", 12.0), ("en3b_card", 9.0)]                             # eleven and a half beats of the song, then the lights are out
OLD = dict(en3_card=6.0, pi1_stuck=3.5, mo3_yank=9.5, bu1_dart=13.0, bu2_launcher=11.0, bu3_drop=6.0, ea1_stuck=8.0, ea2_aim=9.0, ea3_shot=9.0, ea4_flight=7.0, ea5_flip=8.0, ea7_pull=10.0, ea9_home=6.5, ma1_mars=21.0, mo5_far=23.0, en2_back=6.0, en4_anchor=10.0, mo4b_orbit=10.0, mo3b_yank=8.0, mo6_whack=12.0, en4b_anchor=11.0, mo1_noair=10.5, sp1_wake=7.0, sp2_made=9.0, sp3_happy=9.0, sp4_stuck=7.0, sp5_alone=10.0, sp6_dark=7.0, sp7_still=9.0, bu0_rise=3.0, bu1b_dart=30.0, bu2b_launcher=19.0, bu3b_drop=6.0)      # first version, not in the film any more; the code of the scenes still reads their lengths
BIG = 2.4                                                    # the rover is this much bigger than in the first version
def rover(k): return BIG if k[:4] in ("ea2b", "ea9b", "ma1b", "mo5b", "mo6_", "mo6b", "en5_") else 1.0      # scenes that build it bigger; in the others the launcher and the dart are drawn 1 / BIG as large on the old one, which looks the same
def solar(k): return k[:4] in ("bu3b", "bu3c", "bu4_", "ea1b", "ea2b", "ea3b", "ea4b", "ea5b", "ea7b", "ea9b", "ma1b", "mo5b", "mo6_", "mo6b", "en5_")      # solar cells on the deck behind the launcher; the kept Moon scenes and what joins on to them stay plain
SEC = {**OLD, **dict(ORDER)}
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
