"""Part K: what three hurried readers did not find on 24 December 2026 (README, "Cold hands"): pounds, a film without the scale, half a piece in the soil,
a neighbour, a zip, an empty phone page, lost numbers. And answers that began with the wrong line."""
from tree_j import *
def do(i, *lines): N[i]["do"] = list(lines)

# ---- garden
E("sp_lb", "Pounds are fine. Write lb beside every number", [
    "<b>Stop at 33 lb.</b> That is 15 kg.",
    "Test: 2 litres of water show about <b>4.4 lb</b> (2.0 kg).",
    "Do not change the unit in the middle of a round, and do not work it out in your head. Circle <b>lb</b> on the form.",
    "Between two rounds: many scales have a button for the unit. Then 2 litres show 2.0."],
    [("GT", "hang up 2 litres of water in a bag, it should show about 2.0 kg"), ("GY", "**One pull: at 15 kg**")], pic="s_screw", risk="pull", still="sp_j1")
N["sp_lb"].update(ol="Clear. Back to the start", sl="The number is wrong or it stays")
item("m_spull", "The scale shows lb, not kg", "s_screw", "sp_lb", 3)
E("sp_nof", "This pull has no number. Do the whole round again", [
    "Nobody remembers a number for the form. Leave the line empty, write <b>scale</b> beside it.",
    "<b>New ground, the whole round, a new round number.</b>",
    "First one practice pull. Play the film: can you read every number, the slip and the ruler?",
    "The phone stands close to the scale. Sun on the display? Make shade."],
    [("GY", "the kilos of this pull are lost."), ("GY", 'Write "scale" and do the whole round again.'), ("GY", "Plays the film: can you read every number? The slip and the ruler too?")], pic="s_cord", risk="pull")
N["sp_nof"].update(ol="Written down. Back to the start")
item("m_spull", "The film does not show the scale", "s_cord", "sp_nof", 7)
E("sp_half", "Cord off first. Then dig out every bit", [
    "Glove on: the broken edge is sharp. Dig beside it with the garden trowel, not on it.",
    "Count: do both halves make one piece? Nothing of plastic stays in the soil.",
    "Photo of both halves, write <b>broke</b>. Fill the hole.",
    "Spare there? A whole new round. No spare: the day ends here, and that is fine."],
    [("GY", '**A piece breaks:** cord slack, write "broke", dig out every bit, photo.'), ("GY", "No spare left: the day ends here."), ("SC", "fill every hole, take every piece of plastic home")], pic="s_pieces", risk="pull")
N["sp_half"].update(ol="Written down. Back to the start")
item("m_spull", "Half of the piece is still in the soil", "s_pieces", "sp_half", 6)
N["sp_wh"].update(still="sp_half", sl="Half of it is still in the soil")
E("nb", "Cord slack. Then tell them in one sentence", [
    '"We measure how well small printed pegs hold in soil. Nothing flies, no motor, and we fill every hole."',
    "Ask them to stay <b>3 m away</b>, never in line with the cord. Glasses are only on you two.",
    "<b>They come closer, or a child or a dog runs in? Stop, cord off.</b>",
    "Worried? The adult talks to them. Nobody is filmed without a yes."],
    [("GY", "everybody else 3 m away"), ("GY", "or when strangers or children walk in")])
N["nb"].update(ol="Good. Back to the start")
for m in ("m_spull", "m_ssand"): item(m, "Somebody asks what we are doing here", "s_cord" if m == "m_spull" else "s_cart", "nb", fault=m == "m_spull")

# ---- files and phone pages
M("m_file", "File or phone page: what is wrong?", [("*The zip will not open", None, "f_zip"), ("*The today page is white or empty", "t_wifi", "f_white"), ("*My numbers are gone", None, "f_num"), ("*The ticks of the today page are gone", None, "f_tick")])
E("f_zip", "Unpack the zip first, then open the file inside", [
    "<b>Laptop, Windows:</b> right click on the zip, <b>Extract all</b>. <b>Mac:</b> double click.",
    "<b>Phone:</b> save it, tap it in Files. But print from the laptop.",
    "Now drag the file that ends in <code>.3mf</code> into Bambu Studio, not the zip. <b>Open as project.</b>",
    "It says damaged? The download stopped too early. Load the zip again, wait until it ends."],
    [("OP", "Drag the file onto the window of Bambu Studio. If it asks what to do, choose Open as")])
N["f_zip"].update(sl="Still wrong")
E("f_white", "Wait ten seconds. Then load it once more", [
    "Opened inside a chat or as a saved file? Such a preview runs no program. <b>Open the link from the chat</b> in Safari or Chrome.",
    "Bad reception: go to the house, open it there and leave it open. It then works outside too.",
    "Still white? A laptop, or the paper: <b>page 1 of the thin folder</b> has the same days.",
    "<b>Never clear the data of the browser:</b> your ticks and numbers live there."],
    [("CN", "This copy may not work here. Use the link from the chat, or a laptop."), ("KN", "a page that is already open keeps working")], pic="t_wifi")
E("f_num", "Type nothing. Close the page, open the same link again", [
    "Sometimes the phone hands the numbers over only at the second try.",
    "Use the <b>same phone and the same browser</b> as before. Another browser, or the chat, does not know them.",
    "Still gone? The numbers stand on your <b>form</b> and in the <b>films</b>. Type them again from there.",
    "Not in the films either? Then the whole round again. Never from memory.",
    "From now on, after every morning: tap <b>Send all results</b> and send it to yourself."],
    [("SI", "`localStorage` sometimes answers \"empty\" for a whole visit, although the numbers are there."), ("HT", "**Send all results** (or **Save all results as a file**) when you are done: one tap, one text file with everything. Send it to yourself.")])
E("f_tick", "The page asks you: What is done already?", [
    "Tap everything that is done, also the answer of the drill test. That takes a minute.",
    "You have sent yourself the line that begins with <b>TODAY PAGE</b>? Choose the code and paste it.",
    "No question comes, only the first day? Load the page again."],
    [("RM", "What is done already?"), ("RM", "It begins with TODAY PAGE.")])
item("m_print", "The zip will not open", None, "f_zip", 3, False)
item("m_small", "A file or a phone page: zip, white page, numbers gone", "t_wifi", "m_file", fault=False)

# ---- answers that began with the wrong line
N["ask"]["do"][0] = "<b>Stop here.</b> Cord slack, hands away. Has it a motor or a battery? Plug out, battery out."
do("sd_no", "<b>First look at the thick end.</b> Two dents: turn right. One dent: turn left. Turned the other way, or the point broken? Then nothing is decided yet.",
   "<b>Never push harder than 1 kg.</b> No cable plans yet: 5 cm at most.",
   "All the ground dry, also the bed? <b>Too dry to say. Water one spot (one can, two evenings before) and try again.</b>",
   "Turned right, point whole, ground moist? Then it is a NO, and that counts. Write the mm, also 0. Photo of the page into the chat.",
   "Enough for today. Another day: <b>the other drill, a second place, 1 kg, 5 tries.</b> Print no strong black parts and no launcher now.")
N["sd_no"].update(t="Did not go in? First check the direction", kind="fix"); N["sd_no"]["src"].append(("BI", "No cable plans yet: at 5 cm stop, that is enough and a yes."))
do("sd_br", "Glove on. <b>Take the broken piece out of the ground, it is sharp.</b>", "Write on the form that the point broke, and after how many turns.",
   "Take the other drill, in a second place. It turns the other way: two dents right, one dent left.", "It hit a stone? Then do that try again on a new spot.")
item("m_sdrill", "The drill turns and turns, but gets no deeper", "d_bite", "sd1", 1)
rename("m_ssand", "The big cart tips forward", "The cart tips forward")
rename("m_stab", "The scoop only slides on top", "Kitchen, in the salt: the scoop only slides")
do("ss_tip", "<b>Stop the pull.</b> Rear wheels lift: write <b>lifts</b>.", "Pull level. The cord sits in the hole under the front edge.", "Dig it in to the axles. Tie the bottles down along the cart.",
   "Never more than: 2 kg cart <b>6 kg</b>, 5 kg cart <b>15 kg</b>. On hard ground it tips earlier: at 3.5 kg, a 3 kg cart at 5.5, a 5 kg cart at 9.")
N["ss_tip"]["t"] = "Is it dug in deep enough?"
do("ps2", "Glasses on. <b>Cut it small first, then pull sideways.</b> Never pull harder: cut it smaller.", "Hold the piece right beside the support, never at the far end. Never lever against a thin wall.",
   "Long lips: scrape <b>along</b> them with a small flat screwdriver.", "Pictures of every place: sheet <b>Take_the_supports_off</b>, in First_week.zip.")
N["ps2"]["src"].append(("SUP", "It does not come off? Cut it"))
item("m_print", "A corner lifts while it still prints", "k_brim", "rp_rim", 1, False)
do("pl_brim", "<b>Wash the printer's plate first:</b> water and dish soap. Do not touch it again.", *[x for x in N["pl_brim"]["do"] if "Launcher" in x or "Dart" in x], "Do not press Arrange.")
do("sp_cord", "The loop goes round the piece <b>in its groove</b>, right at the ground. Pull <b>level</b>, scale flat on the board.", "Cord fluffy or half cut? Take the other one.",
   "Write <b>slipped</b> beside the number (phone page: tap <b>stone</b>, write it in the note).", "Whole round again in new ground, with a new number. Both rounds go to the reader.")

# ---- after a fourth reader (10 of 10 found): the word that matters most stands in the heading
N["sp_lb"]["t"] = "lb is fine. Stop at 33 lb"
do("sp_lb", "33 lb is 15 kg. Write <b>lb</b> beside every number, circle <b>lb</b> on the form.", *N["sp_lb"]["do"][1:2], "Do not change the unit in the middle of a round. Do not work it out in your head.", N["sp_lb"]["do"][3])
N["sp_half"]["t"] = "Cord off, glove on. Dig out every bit"
do("sp_half", "The broken edge is sharp. Dig beside it with the garden trowel, not on it.", *N["sp_half"]["do"][1:])
N["sd_br"]["t"] = "Glove on. Take the sharp point out of the ground"
do("sd_br", "Dig beside it with a trowel, not deeper than the drill was. Not found? Mark the place, tell the adult.", *N["sd_br"]["do"][1:])
N["nb"]["t"] = "Cord slack. They stay 3 m away. Then tell them"
N["nb"].update(sl="Something else")
do("nb", N["nb"]["do"][0], "Never in line with the cord. Glasses are only on you two.", *N["nb"]["do"][2:])
do("f_white", "<b>Never clear the data of the browser:</b> your ticks and numbers live there.", *N["f_white"]["do"][:3])
do("rp_rim1", "<b>Let the plate get cold</b> before you take pieces off. The nozzle stays hot: hands away.", "Wash the plate with dish soap, dry it, no fingers on it.", "Open the file again as project and print. This cost only 20 minutes.")
N["rp_rim1"]["src"].append(("RF", "Let the plate cool before you take pieces off."))
do("sd4y", "<b>Do not push harder to make it a yes.</b> The next line of the sheet has more push.", "Write the mm after 10, 20 and 40 turns. Not in at all is <b>0</b>. Skated away: 0, and <b>skated</b> beside it.",
   "Lawn, or dry like powder? Go to bare soil. Water one spot (one can, two evenings before) and try again.", "All lines done? Then tap <b>What next</b>.")
N["sd4y"]["src"].append(("DG", "Water one spot (one can, two evenings before) and try again."))

# the change of plan of 24 December: only line B decides about the big scoop, the nail left the plan
N["st_dr"].update(q="Are you doing the ten drops of page 9, line B?", look=["Page 9 of the thin folder, with the small sharp scoop and a cup of 50 g. Lines A and C are only for fun."])
do("st_dry", "Not bitten: write N. In doubt: N.", "Only <b>line B</b> decides, laid down by hand. <b>8 or more Y: print the big scoop.</b> Fewer: do not print it, that saves 4.4 hours.", "3 N in line B: stop, 8 can not be reached any more.")
N["st_dry"]["src"].append(("TF", "Only line B decides."))
do("no_scale", N["no_scale"]["do"][0].replace("no drill, no nail", "no drill test"), *N["no_scale"]["do"][1:])

# one day, five papers (docs/build/test_one_day.py): the sand is dug 20 cm deep, so it needs the cable plans too
do("ss_s", N["ss_s"]["do"][0], N["ss_s"]["do"][1], "The owner said yes, and the cable plans (byda.com.au) say: no pipe, no cable. <b>No answer yet? No digging, no pull.</b>", *N["ss_s"]["do"][2:])
N["ss_s"]["src"].append(("TF", "No pipe, no cable where we dig: the plans (byda.com.au) say so."))
