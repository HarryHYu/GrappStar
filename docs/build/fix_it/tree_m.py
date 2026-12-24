"""Part M: five sheets of 24 December 2026, each at most three taps from the moment in which it is needed: one hour in the garden, press after a yes,
somebody holds the dart, does the leg tip it over, the first ten seconds with power."""
from tree_l import *

# ---- small tests
E("one_h", "One hour: one piece, five to seven pulls", [
    "<b>First the cable plans and the drill test.</b> No hammer, no cord, no pull without the adult. Glasses on, both. Nobody in line with the cord.",
    "The day before: the thick stick and its spare are printed, 10 places marked with twigs, 40 cm apart. Is the soil dark and moist down to 15 cm?",
    "About 7 minutes for each pull. <b>Stop at 15 kg.</b> After minute 50 no new pull.",
    "At least five good pulls, else no answer.",
    "It says how many kilos <b>one</b> piece holds. It never says which piece holds more."],
    [("OH", "Two things first: an adult has the plans of cables and pipes (byda.com.au), and the drill test of the thin folder, page 4, is done."), ("OH", "No hammer, no cord, no pull without the adult"), ("OH", "Mark 10 places with twigs, 2 rows, 40 cm apart"),
     ("OH", "dark and moist down to 15 cm?"), ("OH", "about 7 minutes each"), ("OH", "Stop at 15 kg"), ("OH", "Begin no new pull."), ("OH", "At least five good pulls, else no answer."), ("OH", "How many kg does ONE piece hold"), ("OH", "Nobody in line with the cord")], kind="fix", pic="s_pieces")
N["one_h"].update(ol="Clear. Back to the start")
item("m_late", "We have only one hour in the garden", "s_pieces", "one_h", 0)
E("pr_a", "Press once more, right after the try", [
    "Only for the lines with 150 g. Leave the drill in the ground. <b>No cable plans? It is not deeper than 5 cm.</b> Glasses on.",
    "Take the <b>spare</b> drill. Point on the cardboard on the scale, other hand away.",
    "Eyes shut. Press as hard as you pushed just now. Somebody else reads the grams.",
    "<b>181 g or more, and the try was a yes?</b> It does not count yet. Once more, softer, 10 cm beside it.",
    "Three times too strong: write <b>no yes</b>."],
    [("PRA", 'Only for the two lines "150 g, leaning" and "150 g, flat".'), ("PRA", "leave the drill in the ground. Take the spare drill, set its point on the cardboard, other hand away. Eyes shut, press as hard as you pushed just now. Somebody else reads the grams"),
     ("PRA", "A yes with 181 g or more does not count yet."), ("PRA", "Do that try again, 10 cm beside it"), ("PRA", 'write "no yes"'), ("PRA", "Glasses on. No cable plans: still stop at 5 cm.")], kind="fix", pic="d_bite")
N["pr_a"].update(ol="Clear. Back to the start")
item("m_small", "The drill went in: did I push too hard?", "d_bite", "pr_a", 1)

# ---- the dart
E("sh_h", "Tie the leg first. Hold out the body", [
    "One hair tie round the leg's wide end and both drills. A bit of eraser on each point. A folded towel on the table.",
    "Hand it over the towel, belly down, flat into their palm. <b>Drills and leg are only for looking.</b>",
    "Small children only look. Keep the points away from eyes.",
    "It fell or broke? Pick up every piece into a cup. Broken edges cut. White line or crack: put it away.",
    "Motors inside: nobody swings arms or leg by hand. Held with tape: do not hand it out."],
    [("SHO", "One hair tie round the leg's wide end and both drills. A bit of eraser on each point. A folded towel on the table."), ("SHO", "Hold out the body first, belly down, flat into their palm. Drills and leg are for looking."),
     ("SHO", "Keep the points away from eyes, small children only look."), ("SHO", "Pick up every piece into a cup. White line or crack: put it away."), ("SHO", "Motors inside one day: nobody swings arms or leg by hand any more."), ("SHO", "Held with tape? Do not hand it out.")], kind="fix", pic="v_12")
N["sh_h"].update(ol="Clear. Back to the start")
item("m_dart", "Somebody wants to hold the plastic dart", "v_12", "sh_h", 2)
E("lt_h", "A thread holds the leg. Does the dart fall onto its belly?", [
    "No motor, no battery, soft nose off. Tape each drill flat to the body. Glasses on. <b>Never press on the leg,</b> never pull at it.",
    "Thread round the leg's wide end. Pen dots at 15.6, 13.8 and 12.1 cm. The dot you need sits on the edge of the front end, tape the thread to the belly.",
    "Stand it on its front end and the leg's end, towel on the belly side. Open the hand, do not push.",
    "First dot: it stays standing. It falls? Stop, send the film.",
    "Second dot, ten tries: <b>8 or more on the belly</b> is good. Fewer: ten tries with the third dot. Never say that it always gets up."],
    [("LGT", "The plastic dart, built, no motor, no battery, soft nose off."), ("LGT", "tape each drill flat to the body, not over the leg. The leg breaks at about 0.6 kg: never press on it."), ("LGT", "A pen dot 15.6 cm from that end, a second one at 13.8 cm, a third at 12.1 cm.".replace("A pen", "a pen")),
     ("LGT", "Open the hand, do not push."), ("LGT", "It falls? Stop, send the film"), ("LGT", "8 or more B: the leg's shape does its part. Stop, done. 7 or fewer: ten tries with the third dot"), ("LGT", 'Never say "it always gets up".')], kind="fix", pic="v_12")
N["lt_h"].update(ol="Clear. Back to the start")
item("m_dart", "Does the leg tip the dart over? 45 minutes, no motor", "v_12", "lt_h", 3)

# ---- the first ten seconds with power: not in these weeks, page 1 of the folder. The red page is the sheet, the menu is its last table
S("ft_s", "One hand stays on the plug. Out is always right", [
    "<b>Hot, hissing, smelling, smoking or getting bigger, any battery:</b> do not touch it. Everybody out, door closed, <b>000</b>.",
    "Off: <b>the plug first, alone.</b> Count to five. Then the red clip, tape on it, then the black clip.",
    "<b>Not in these weeks:</b> no motor with a battery, no battery in the dart. Later an adult is there, glasses on, nothing metal on the table.",
    "The other person looks: the number stays at 8.0, no pop, no smell, nothing moves. Else say <b>out</b>."], "m_ft",
    [("FTS", "Hot, hissing, smelling, smoking or getting bigger: do not touch it, do not carry it, everybody out, door closed, 000."), ("TF", "no motor with a battery, no battery in the dart"), ("FTS", "An adult is there, glasses on"),
     ("FTS", "First, always, alone."), ("FTS", "red clip off, tape on it, then the black clip."), ("FTS", '"Out" is always right.')], "cells", btn="The plug is out, nothing is hot", pic="b_loopplug")
M("m_ft", "First ten seconds with power: what did you see?", [("*The number fell at once", "t_meter", "ft_n"), ("*A pop and a smell when the power came on", None, "ft_p"), ("*One board got warm at once", None, "ft_w"), ("*8.0 stays, but no KEDGE after a minute", "t_wifi", "ft_k"), ("*A motor turned by itself", None, "fb_mv")])
E("ft_n", "Plus and minus touch somewhere. Look for it without power", ["Power stays off. Meter on beep.", "Measure <b>IN+ to IN-</b> at the converter, then <b>VIN to GND</b> at both drivers. It beeps: there it is.", "Then the wire check, side 2."],
  [("FTS", "plus and minus joined on the motor supply or at the converter"), ("FTS", "power off: meter on beep, IN+ to IN-, VIN to GND at both drivers. Then the wire check, side 2")], pic="t_meter")
E("ft_p", "No second try tonight", ["Probably red and black were exchanged, at the clips or at the converter.", "Which board smells? <b>Do not use it again.</b>", "Photo of the board and the clips, ask in the chat."],
  [("FTS", "red and black exchanged, at the clips or at the helper"), ("FTS", "which board smells? Do not use it again. Photo, ask."), ("FTS", "No second try tonight")], kind="stop")
E("ft_w", "Let it get cold. Then look for a hair of solder", ["Power stays off.", "Magnifier: look at this board's holes.", "Meter on beep: each hole to the one beside it."],
  [("FTS", "a solder hair at this board"), ("FTS", "let it get cold. Magnifier, beep this board's holes to their neighbours")])
E("ft_k", "The small computer gets no 5 volts", ["Power off.", "Look at wires <b>15, 16 and 17</b>.", "Look at the diode: is its stripe on the right side?"],
  [("FTS", "5 volts do not reach the small computer"), ("FTS", "off. Wires 15, 16, 17, the diode's stripe")], pic="t_wifi")
item("m_dart", "The first ten seconds with power", "b_loopplug", "ft_s", 8)
for i in ("ft_n", "ft_p", "ft_w", "ft_k"): N[i]["risk"] = "cells"          # also from the search box: the red page first
