"""What the student could say, with the clock of the film. python say.py prints the words per second of every line (over 2.6 is too fast) and writes SAY.md. Change the words here, then run it.
(shot, second within the shot at which the line starts, seconds it may last, words). Empty places are on purpose: the pictures speak there."""
import timeline as TL
SAY = [
 ("sp2b_made", 0.25, 1.4, "Years of work."),
 ("sp2b_made", 1.75, 2.9, "About a billion dollars, for two rovers."),
 ("sp1b_wake", 0.45, 4.85, "Mars, 2004. A robot called Spirit opens its eyes."),
 ("sp3b_happy", 0.25, 2.7, "It was built to last three months."),
 ("sp3b_happy", 3.0, 2.7, "Five years later, it was still going."),
 ("sp4b_stuck", 0.7, 3.0, "Then it drove into soft sand."),
 ("sp5b_alone", 0.15, 1.95, "NASA tried for months."),
 ("sp5b_alone", 2.3, 2.4, "It moved thirty four centimetres."),
 ("sp7b_still", 0.55, 1.6, "It's still up there."),
 ("sp7b_still", 2.2, 2.7, "So how do you pull yourself out?"),
 ("pi1b_stuck", 2.9, 2.5, "Sailors have a trick."),
 ("pi3_pull", 0.6, 3.8, "Anchor out ahead, pull yourself along. It's called kedging."),
 ("ca1_cart", 2.6, 3.0, "Does it work on land?"),
 ("ca1_cart", 9.1, 1.1, "Mostly."),
 ("ca1_cart", 10.65, 1.35, "Now to the Moon."),
 ("mo4_empty", 0.3, 3.9, "In real life, nobody's there to throw it anyways..."),
 ("bu4_title", 6.977, 3.1, "GrappStar."),
 ("ea1b_stuck", 2.4, 5.0, "First it has to work here. The rover is stuck."),
 ("ea2b_scan", 0.4, 8.2, "It'll scan the ground ahead."),
 ("ea3b_shot", 6.0, 2.8, "And off it goes."),
 ("ea4b_flight", 0.6, 5.8, "The rover can't see everything, so the dart will look too."),
 ("ea4b_flight", 7.2, 7.6, "So the rope will slow it down in little tugs."),
 ("ea5b_flip", 2.5, 4.4, "Then the leg tips it over, and the arms roll it upright."),
 ("ea6_drill", 0.6, 7.0, "The arms push down, it stands up on its drills, and they bite."),
 ("ea6_drill", 8.4, 5.4, "The rope will give little tugs to help them settle in."),
 ("ea9b_home", 4.3, 2.1, "Ready for the next go."),
 ("ma1b_mars", 0.6, 4.6, "Now to Mars."),
 ("ma1b_mars", 5.8, 5.6, "With about a third of the gravity, it could fly up to fourteen metres."),
 ("mo5b_far", 0.8, 6.0, "And on the Moon, with one sixth of the gravity, up to thirty two metres."),
 ("en1_size", 5.4, 2.4, "It's far too weak for Spirit."),
 ("en1_size", 8.2, 2.2, "Bigger rovers need bigger anchors."),
 ("en5_uses", 0.25, 2.75, "It could do more than get unstuck."),
 ("en5_uses", 3.0, 3.95, "Down into craters, up hills, or pull out a friend."),
]


def clock(t): return "%d:%04.1f" % (t // 60, t % 60)


if __name__ == "__main__":
    out = ["# What you could say, with the clock", "", "Say it in your own words, this is only a draft that fits the pictures. Where nothing stands, stay quiet: the pictures or the sounds speak.", "", "| Start | Until | You say |", "|---|---|---|"]; last = -1; words = 0
    for k, a, d, s in SAY:
        t = TL.start(k) + a; n = len(s.split()); words += n; assert t >= last - 0.01, k; assert a + d <= TL.SEC[k] + 0.01, (k, "runs into the next shot"); last = t + d; print("%-13s %6s  %.1f words/s %s" % (k, clock(t), n / d, "TOO FAST" if n / d > 2.6 else "")); out.append(f"| {clock(t)} | {clock(t + d)} | {s} |")
    open(__file__.replace("say.py", "SAY.md"), "w").write("\n".join(out) + "\n"); print(words, "words,", round(sum(q[2] for q in SAY)), "seconds of", round(sum(q for _, q in TL.ORDER)))
