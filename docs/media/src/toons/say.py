"""What the student could say, with the clock of the film. python say.py prints the words per second of every line (over 2.6 is too fast) and writes SAY.md. Change the words here, then run it.
(shot, second within the shot at which the line starts, seconds it may last, words). Empty places are on purpose: the pictures speak there."""
import timeline as TL
SAY = [
 ("sp1_wake", 3.0, 3.8, "Mars, 2004. A robot called Spirit opens its eyes."),
 ("sp2_made", 0.3, 8.4, "Years of work, and about a billion dollars for it and its twin. All to drive around on another planet."),
 ("sp3_happy", 0.4, 3.0, "It was built to last three months."),
 ("sp3_happy", 5.4, 3.0, "It lasted six years."),
 ("sp4_stuck", 1.6, 2.4, "Then it drove into soft sand."),
 ("sp5_alone", 0.8, 8.4, "NASA tried for months. It moved thirty four centimetres. Then winter came, and it couldn't turn its panels to the sun."),
 ("pi1_stuck", 0.6, 2.8, "Sailors solved this ages ago."),
 ("pi3_pull", 0.6, 3.8, "Throw your anchor, pull yourself along. It's called kedging."),
 ("ca1_cart", 2.6, 3.0, "Works on land too."),
 ("ca1_cart", 8.4, 1.4, "Mostly."),
 ("mo2_throw", 2.6, 3.2, "On the Moon it's a bit harder."),
 ("mo3_yank", 5.0, 3.6, "Also, Newton's third law."),
 ("mo4_empty", 0.6, 3.2, "And nobody's up there to throw it anyway."),
 ("bu1_dart", 0.4, 5.0, "So we designed an anchor that throws itself. This is the dart."),
 ("bu1_dart", 6.0, 6.4, "Two drills to dig in, a leg to flip it over, and its own little camera."),
 ("bu2_launcher", 0.4, 8.6, "This is the launcher. Springs throw the dart, one motor pulls the springs back and then winds in the rope."),
 ("bu3_drop", 2.6, 2.4, "GrappStar."),
 ("ea1_stuck", 2.4, 5.0, "First it has to work here. So, the rover's stuck."),
 ("ea2_aim", 0.4, 7.8, "You tap a spot on the camera picture. It works out the distance and checks for rocks."),
 ("ea3_shot", 0.4, 5.2, "The springs hold about as much energy as a cricket ball at fifty."),
 ("ea3_shot", 6.0, 2.8, "And off it goes."),
 ("ea4_flight", 0.6, 5.8, "On the way it films the ground and builds a little map."),
 ("ea5_flip", 1.6, 5.6, "If it lands on its back, the leg just flips it over."),
 ("ea6_drill", 0.6, 7.0, "Now the important bit. The arms push down, it stands up on its drills, and they bite."),
 ("ea6_drill", 8.4, 5.4, "The rope gives little tugs to help them settle in."),
 ("ea6_drill", 14.6, 5.0, "That's a good day. Often it'll stop halfway. We test that next."),
 ("ea7_pull", 0.6, 8.0, "Now it's an anchor. The rope pulls, the wheels help, and the rover climbs out."),
 ("ea8_up", 0.4, 4.2, "Then the drills turn backwards and it lets go."),
 ("ea9_home", 1.4, 4.4, "It gets reeled home, ready for the next one."),
 ("ma1_mars", 1.0, 5.0, "Now the same thing on Mars. Same springs, same dart."),
 ("ma1_mars", 12.0, 7.6, "But with about a third of the gravity, it could fly up to fourteen metres instead of five."),
 ("mo5_far", 0.8, 5.4, "And on the Moon, with one sixth of the gravity, up to thirty two."),
 ("mo5_far", 17.0, 5.6, "The dart's lighter there too, so digging in gets harder."),
 ("en1_size", 0.6, 5.6, "This is only a small prototype. It hasn't been fired yet."),
 ("en1_size", 7.0, 6.8, "A bigger rover needs a bigger anchor. About three to six kilos for one like Spirit."),
 ("en3_card", 0.8, 4.6, "Thanks for watching."),
]


def clock(t): return "%d:%04.1f" % (t // 60, t % 60)


if __name__ == "__main__":
    out = ["# What you could say, with the clock", "", "Say it in your own words, this is only a draft that fits the pictures. Where nothing stands, stay quiet: the pictures or the sounds speak.", "", "| Start | Until | You say |", "|---|---|---|"]; last = -1; words = 0
    for k, a, d, s in SAY:
        t = TL.start(k) + a; n = len(s.split()); words += n; assert t >= last - 0.01, k; assert a + d <= TL.SEC[k] + 0.01, (k, "runs into the next shot"); last = t + d; print("%-13s %6s  %.1f words/s %s" % (k, clock(t), n / d, "TOO FAST" if n / d > 2.6 else "")); out.append(f"| {clock(t)} | {clock(t + d)} | {s} |")
    open(__file__.replace("say.py", "SAY.md"), "w").write("\n".join(out) + "\n"); print(words, "words,", round(sum(q[2] for q in SAY)), "seconds of", round(sum(TL.SEC.values())))
