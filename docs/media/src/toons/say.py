"""What the student could say, with the clock of the film. python say.py prints the words per second of every line (over 2.6 is too fast) and writes SAY.md. Change the words here, then run it.
(shot, second within the shot at which the line starts, seconds it may last, words). Empty places are on purpose: the pictures speak there."""
import timeline as TL
SAY = [
 ("sp1_wake", 0.9, 3.8, "Mars, 2004. A robot called Spirit opens its eyes."),
 ("sp2_made", 0.3, 4.4, "Years of work, all to drive around on another planet."),
 ("sp2_made", 6.2, 2.8, "About a billion dollars, for two rovers."),
 ("sp3_happy", 0.4, 3.0, "It was built to last three months."),
 ("sp3_happy", 5.4, 3.0, "Five years later, it was still going."),
 ("sp4_stuck", 1.6, 2.4, "Then it drove into soft sand."),
 ("sp5_alone", 0.8, 2.2, "NASA tried for months."),
 ("sp5_alone", 4.0, 2.0, "It moved thirty four centimetres."),
 ("sp5_alone", 6.1, 3.9, "Then winter came, and its panels couldn't face the sun."),
 ("sp7_still", 0.6, 4.5, "It's still up there. Nobody could go and pull it out."),
 ("sp7_still", 6.0, 3.0, "So how do you pull yourself out?"),
 ("pi1b_stuck", 2.9, 2.5, "Well, sailors have a trick."),
 ("pi3_pull", 0.6, 3.8, "Anchor out ahead, pull yourself along. It's called kedging."),
 ("ca1_cart", 2.6, 3.0, "Does it work on land?"),
 ("ca1_cart", 7.7, 1.3, "Works on land too."),
 ("ca1_cart", 9.1, 1.1, "Mostly."),
 ("ca1_cart", 10.2, 1.8, "Now try the Moon."),
 ("mo4b_orbit", 6.1, 3.7, "That anchor's coming back. In an hour forty eight."),
 ("mo4_empty", 0.3, 3.7, "In real life, nobody's up there to throw it."),
 ("bu1b_dart", 0.0, 4.7, "So we designed one that throws itself. This is the dart."),
 ("bu1b_dart", 4.9, 3.6, "Batteries, and a board that looks after them."),
 ("bu1b_dart", 9.0, 7.0, "The brain, a sensor that feels when a drill gets stuck, and a camera with live video."),
 ("bu1b_dart", 17.4, 5.6, "Motors for the drills, the arms, and the leg that flips it over."),
 ("bu1b_dart", 25.4, 4.3, "And this sensor knows which way is up, however it lands."),
 ("bu2b_launcher", 1.9, 2.2, "This is the launcher."),
 ("bu2b_launcher", 4.7, 2.2, "Springs throw the dart."),
 ("bu2b_launcher", 7.9, 4.1, "One motor pulls them back and winds in the rope."),
 ("bu2b_launcher", 12.3, 4.2, "The main computer runs everything and gets the dart's video."),
 ("bu2b_launcher", 16.7, 2.2, "Its own camera looks ahead."),
 ("bu3b_drop", 2.6, 2.4, "GrappStar."),
 ("ea1b_stuck", 2.4, 5.0, "First it has to work here. So, the rover's stuck."),
 ("ea2b_scan", 0.4, 8.2, "It'll scan the ground ahead. Rocks are bad, soft soil is good, and it'll pick the best spot itself."),
 ("ea3b_shot", 0.3, 4.8, "The springs pack the energy of a cricket ball at fifty k's."),
 ("ea3b_shot", 6.0, 2.8, "And off it goes."),
 ("ea4b_flight", 0.6, 5.8, "The rover can't see everything, so the dart will look too. Uh oh, a rock."),
 ("ea4b_flight", 7.2, 7.6, "So the rope will slow it down in little tugs, and it'll land short, in the soft spot."),
 ("ea5b_flip", 2.5, 4.4, "Then the leg tips it over, and the arms roll it upright."),
 ("ea6_drill", 0.6, 7.0, "Now the important bit. The arms push down, it stands up on its drills, and they bite."),
 ("ea6_drill", 8.4, 5.4, "The rope will give little tugs to help them settle in."),
 ("ea6_drill", 14.6, 5.0, "That's the best case. It'll usually stop earlier. We test that next."),
 ("ea7b_pull", 0.6, 8.0, "If it holds, it's an anchor. The wheels do most, the rope helps, and the rover climbs out."),
 ("ea8_up", 0.4, 4.2, "Then the drills turn backwards and it lets go."),
 ("ea9b_home", 1.4, 4.4, "Then it's reeled back in, ready for the next go."),
 ("ma1b_mars", 0.6, 4.6, "Now the same thing on Mars. Same springs, same dart."),
 ("ma1b_mars", 5.8, 5.6, "With about a third of the gravity, it could fly up to fourteen metres."),
 ("mo5b_far", 0.8, 6.0, "And on the Moon, with one sixth of the gravity, up to thirty two metres."),
 ("en1_size", 0.6, 4.6, "Just a small prototype, still being built. Nothing's been fired yet."),
 ("en1_size", 5.4, 2.4, "It's far too weak for Spirit."),
 ("en1_size", 8.2, 2.2, "Bigger rovers need bigger anchors."),
 ("en1_size", 10.6, 3.2, "Next up, we try it for real."),
 ("en3_card", 0.8, 4.6, "Thanks for watching."),
]


def clock(t): return "%d:%04.1f" % (t // 60, t % 60)


if __name__ == "__main__":
    out = ["# What you could say, with the clock", "", "Say it in your own words, this is only a draft that fits the pictures. Where nothing stands, stay quiet: the pictures or the sounds speak.", "", "| Start | Until | You say |", "|---|---|---|"]; last = -1; words = 0
    for k, a, d, s in SAY:
        t = TL.start(k) + a; n = len(s.split()); words += n; assert t >= last - 0.01, k; assert a + d <= TL.SEC[k] + 0.01, (k, "runs into the next shot"); last = t + d; print("%-13s %6s  %.1f words/s %s" % (k, clock(t), n / d, "TOO FAST" if n / d > 2.6 else "")); out.append(f"| {clock(t)} | {clock(t + d)} | {s} |")
    open(__file__.replace("say.py", "SAY.md"), "w").write("\n".join(out) + "\n"); print(words, "words,", round(sum(q[2] for q in SAY)), "seconds of", round(sum(q for _, q in TL.ORDER)))
