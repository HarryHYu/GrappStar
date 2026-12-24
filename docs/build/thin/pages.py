"""THE THIN FOLDER, the words. Three marks:
[[key]]   a number that is READ from the long sheet when the page is made (VALUES). Never type such a number here.
~3~       a free number, no rule and no measurement (number of a try, a page, a print file). Everything else with a digit makes the test red.
RULES     (page, words here, long sheet, words there): both must be there, else the test is red."""
N = "docs/next_version/"; SAFE = "docs/safety/SAFE_THIS_WEEK.md"; CARD = "docs/safety/SMALL_TESTS_CARD.md"; PAR = "docs/safety/FOR_A_PARENT.md"; BITE = N + "drill_bite/BITE_TEST.md"; PULL = N + "drill_bite/PULL_IT_THERE.md"
DOOR = "docs/report/after_the_drill_test/THREE_DOORS.pdf"; YES, HALF, NO = (f"docs/report/after_the_drill_test/PLAN_{x}.md" for x in ("YES", "HALF", "NO")); NAIL = N + "soil_hardness/NAIL_TEST.md"; GAR = N + "test_days/GARDEN_DAY.md"; GUIDE = N + "anchor_tests/GARDEN_PULL_TEST.md"
WHEEL = N + "wheel_test/WHEEL_TEST_SHEET.pdf"; TABLE = N + "table_test/TABLE_TEST_SHEET.pdf"; ENDS = N + "drill_bite/plate/DRILL_ENDS_TEST.md"; SAND = N + "which_ground/SAND_DAY.pdf"; SPLAN = N + "test_days/SAND_DAY_PLAN.pdf"; DART = "docs/build/dart_one_evening/DART_ONE_EVENING.pdf"; DIG = N + "which_way/DOES_IT_DIG_IN.md"; JAN = N + "which_way/JANUARY.md"; MOT = "base/stages/0_measuring_card/0_measuring_card.pdf"; TODAY = "docs/build/TODAY.md"
X = r"([\d.]+)"

VALUES = dict(                                          # key: (long sheet, pattern with one group)
    push=(BITE, rf"until it shows {X} g"), push3=(BITE, rf"then {X} kg\."), turns=(BITE, rf"up to {X} turns"), lean=(BITE, rf"leaning about {X} degrees"), flat=(BITE, rf"much lower, about {X} degrees"), apart=(BITE, rf"New spot for every try, {X} cm"),
    yes=(BITE, rf"past {X} cm and still going"), no=(BITE, rf"still under {X} cm after"), deeper=(BITE, rf"the right way got {X} cm deeper"), handmax=(BITE, rf"Never push harder than {X} kg"), sheetmin=(TODAY, rf"in the garden, {X} minutes, by hand"),
    dpull=(PULL, rf"Stop at {X} kg,"), dmoved=(PULL, rf"when the drill has moved {X} cm"), dsec=(PULL, rf"slowly, about {X} seconds"), full=(DOOR, rf"all the way in, about {X} cm"), few=(DOOR, rf"Fewer than {X} of 10 on one"), weak=(YES, rf"5 cm deep and under {X} kg"), dart=(HALF, rf"can give about {X} g on each drill"),
    spots=(NAIL, rf"{X} spots, 20 cm apart"), spotcm=(NAIL, rf"spots, {X} cm apart"), rod=(NAIL, rf"A long nail about {X} mm thick"), rodstop=(NAIL, rf"Stop at {X} kg"), r1=(NAIL, rf"Rings of tape on it, {X}, 60"), r2=(NAIL, rf"Rings of tape on it, 30, {X} and"), rout=(NAIL, rf"At {X} of the 10 spots"), rboard=(NAIL, rf"kitchen scale up to {X} kg"), rgood=(NAIL, rf"\| under 0.5 kg \| under {X} kg"), rbad=(NAIL, rf"\| 1 to 2 kg \| {X} to 0.5 kg \| no"),
    big=(CARD, rf"both big screws, plate, ploughs \| {X} kg"), cartsand=(CARD, rf"\| Sand, cart \| {X} kg"), turned=(CARD, rf"a helper turns the wheels: {X} kg"), scoop=(CARD, rf"scoop {X} kg, plough"), adult=(CARD, rf"An adult is there for pulls over {X} kg"), away=(CARD, rf"All others {X} m away"),
    am=(SAFE, rf"Outside from {X} to 10 in"), am2=(SAFE, rf"Outside from 6 to {X} in"), pm=(SAFE, rf"or after {X}\."), hot=(SAFE, rf"{X} °C or more: not today"), burn=(SAFE, rf"{X} minutes under cool running"), seven=(SAFE, rf"Big plates start at {X} in"), line=(SAFE, rf"shows the spot, {X} m from every likely line"), deep=(PAR, rf"Nothing deeper than {X} cm in the ground"),
    rounds=(GAR, rf"Day one: rounds 1 to {X}, 18"), pulls=(GAR, rf"Day one: rounds 1 to 6, {X} pulls"), r12=(GAR, rf"Day two: rounds 7 to {X},"), eleven=(GAR, rf"Day two, rounds {X} and 12"), water=(GAR, rf"so {X} watering cans"), sticks=(GAR, rf"write 1 to {X} big on"), twigs=(GAR, rf"Marks {X} places with short twigs"), gap=(GAR, rf"5 rows of 6, {X} cm apart"), bottle=(GAR, rf"Hangs up {X} litres"), ticks=(GAR, rf"Pull level, 1 cm every {X} ticks"), minute=(GAR, rf"ticking clock app \({X} ticks"), first5=(GAR, rf"highest number in the first {X} cm"), nofive=(GAR, rf"Fewer than {X} rounds: no result"), late=(GAR, rf"It is {X}:15\?"), evening=(GAR, rf"The evening, about {X} minutes"), cord=(GAR, rf"{X} m, a loop in each end"), gplate=(GAR, rf"`01a_garden_first_three.3mf`, {X} h 51"), gplatem=(GAR, rf"`01a_garden_first_three.3mf`, 2 h {X}"),
    cgrams=(WHEEL, rf"until the cart weighs {X} g without"), roll=(WHEEL, rf"must roll with less than {X} g"), moved=(WHEEL, rf"when the cart has moved {X} cm"), cupstop=(WHEEL, rf"Stop at {X} g in the cup"), wrounds=(WHEEL, rf"Blocked is higher in 7 or {X} of 8"), helps=(WHEEL, rf"Blocked is higher in {X} or 8 of 8"), twice=(WHEEL, rf"\"divided by\" is {X} or more"), rim=(WHEEL, rf"smooth with the ruler, {X} mm under"), back=(WHEEL, rf"rear wheels {X} cm from the back"),
    tl=(TABLE, rf"inside at least {X} cm long"), tw=(TABLE, rf"long, {X} cm wide"), td=(TABLE, rf"cm wide, {X} cm deep"), salt=(TABLE, rf"About {X} kg of dry table salt"), way=(TABLE, rf"when the piece has moved {X} cm"), scup=(TABLE, rf"or at {X} kg in the cup"), slo=(TABLE, rf"Scoop digs in, {X} to 220"), shi=(TABLE, rf"Scoop digs in, 90 to {X} g"), slide=(TABLE, rf"slides on top, under {X} g"), srounds=(TABLE, rf"plate, block, {X} rounds"), start=(TABLE, rf"The start is {X} cm from"), nose=(TABLE, rf"nose {X} mm in the salt"),
    d1=(DIG, rf"Let it fall from {X} cm above the salt"), dpullcm=(DIG, rf"until the scoop has moved {X} cm"), dyes=(DIG, rf"A: {X} or more: print the big one"), dcup=(DIG, rf"Cup and salt together weigh {X} g"), dprint=(DIG, rf"small_scoop_sharp_PLA\.3mf` \({X} minutes"), dhours=(DIG, rf"before the print of {X} hours"),
    j1=(JAN, rf"with only Diamond and sand on {X} or 3"), j2=(JAN, rf"with only Diamond and sand on 2 or {X}"), j3=(JAN, rf"on 2 or 3 and on {X} or 10 January"), j4=(JAN, rf"on 2 or 3 and on 9 or {X} January"), jdeck=(SPLAN, rf"cart deck {X} h"), jwheels=(SPLAN, rf"cart wheels {X} h"), jscoop=(SPLAN, rf"middle_scoop_sharp, {X} h"), secs=("docs/report/FILMING_PLAN_2.md", rf"{X} seconds at most, one second over"),
    scoins=(SAND, rf"Do not thin the middle rib\. {X} g of coins"), scoin2=(SAND, rf"near the nose, {X} g on each side of the line end\. Bambu|near the nose, {X} g on each side"), slong=(SAND, rf"in every pull of the day\. Pull {X} cm"), race=(SAND, rf"middle one of five: {X} kg or more"),
    m01=("docs/next_version/faster_print/print_these_next/list.json", r'"file": "01a_garden[^}]*?"minutes": (\d+)'), m04=("docs/next_version/faster_print/print_these_next/list.json", r'"file": "04_wheels[^}]*?"minutes": (\d+)'), m03=("docs/next_version/faster_print/print_these_next/list.json", r'"file": "03_white[^}]*?"minutes": (\d+)'), m12=("docs/next_version/faster_print/print_these_next/list.json", r'"file": "12_four[^}]*?"minutes": (\d+)'), m10=("docs/next_version/faster_print/print_these_next/list.json", r'"file": "10_bearing[^}]*?"minutes": (\d+)'),
    cord5=(CARD, rf"pulled with {X} kg, gets less than"), cordcm=(CARD, rf"gets less than {X} cm longer"),
    eturns=(ENDS, rf"turn slowly, up to {X} turns"), erounds=(ENDS, rf"new for each round\. {X} rounds"), wire=(ENDS, rf"Cut {X} mm of 1 mm steel wire"), wirem=(ENDS, rf"Cut 58 mm of {X} mm steel wire"), e2=(HALF, rf"start again with {X} g"),
    skg=(SAND, rf"stuck {X} kg cart come out"), sway=(SAND, rf"1 cm a second, at least {X} cm"), sdeep=(SAND, rf"dry sand {X} cm deep"), helpm=(SAND, rf"in at least 5 of 6 rounds and {X} or more in the middle one: turning"), swin=(SAND, rf"over 1 in at least {X} of 6 rounds"), pmin=(BITE, rf"All five together: {X} more minutes"), pdiff=(BITE, rf"at least {X} mm deeper in 5 of 5 pairs"), srounds5=(SAND, rf"After round {X} stop, good or bad"), lanes=(SPLAN, rf"Marks lanes {X} cm apart"),
    irontemp=(DART, rf"melt five in at {X} °C"), brassok=(DART, rf"about {X} mm wide, melt five"), brassno=(DART, rf"about {X} mm wide, melt none"), out=(DART, rf"{X} mm stay outside"),
    photo=(MOT, rf"about {X} cm away"), usd=(PAR, rf"costs US\${X}"), go=(PAR, rf"decide on {X} January"), pay=(PAR, rf"pay on {X} January"), dia=(PAR, rf"handed in on {X} January"), bed1=(PAR, rf"Sat {X}, Sun 27 Dec"), bed2=(PAR, rf"Sat 26, Sun {X} Dec"), g1=(PAR, rf"Mon {X}, Tue 29 Dec"), g2=(PAR, rf"Mon 28, Tue {X} Dec"), dartday=(PAR, rf"Sat {X} Jan"), sandday=(PAR, rf"Sun {X} Jan"), before=(PAR, rf"Before {X} January: yes or no to face"),
    ghours=(PAR, rf"there all the time, {X} hours \| \| Sat 2|there all the time, {X} hours"), shours=(PAR, rf"No dry sand near\? Day off \| there all the time, {X} hours"), joule=(PAR, rf"up to {X} joules"), times=(PAR, rf"over {X} times what a hard"), buy=(PAR, rf"about A\${X} of parts"),)

FORM3 = lambda rows, n=3, cell="<td><i></i> mm<br><s></s> going", head="try": "<table class=form><tr><th><th>" + "<th>".join(f"{head} ~{i + 1}~" for i in range(n)) + "".join(f"<tr><th>{r}" + (cell if isinstance(cell, str) else cell(k)) * n for k, r in enumerate(rows)) + "</table>"
PAGES = []
P = lambda title, body, more, img="": PAGES.append(dict(title=title, body=body, more=more))
IMG = lambda f, mm: f"<img src='{f}' style='max-height:{mm}mm'>"

P("Start here: all you need until ~15~ January", """
<p class=b>Read this page and page ~2~ now. <u>Give page ~3~ to a parent today.</u> After that only the page of the day.</p>
<table class="plan days"><tr><th>Day<th>You do<th>Page<th>Printer, file in Print_these_next.zip
<tr><td>Thu ~24~ Dec<td><b>~1~. Write to the Conrad organiser, a parent in copy: how much AI help is allowed, and how do we say it?</b> No yes by [[go]] January = no Conrad. ~2~. One photo, five things. ~3~. After [[pm]], with an adult: <b>drill, ordinary ground</b><td>~10~, ~4~<td>~01a~, garden pieces, [[m01]] min
<tr><td>Sat [[bed1]] Dec<td><b>Drill, loose soil.</b> Rain or no cable plans: bucket under a roof. Clean the dart<td>~4~, ~10~<td>
<tr><td>Sun [[bed2]] Dec<td><b>Which door? Drill again, nail.</b> Cable plans there? Pack for the garden<td>~5~, ~6~, ~7~<td>~04~, wheels and scoops, [[m04]] min. ~01a~ again: spares
<tr><td>Mon [[g1]] Dec<td><b>Garden, first morning.</b> Four photos of the motor<td>~7~, ~8~, ~10~<td>~03~, white card, [[m03]] min
<tr><td>Tue [[g2]] Dec<td><b>Garden, second morning.</b> Write<td>~7~, ~8~<td>HALF or NO: ~12~, four drill ends, [[m12]] min
<tr><td>Wed ~30~ Dec<td>Kitchen table, salt<td>~9~<td>~small_scoop_sharp~ (folder scoop_edge), [[dprint]] min
<tr><td>Thu ~31~ Dec<td>HALF or NO: <b>four drill ends, early.</b> Write<td>~11~<td>
<tr><td>Sat [[dartday]] Jan<td><b>Write.</b> Put the dart together, today or on Sunday<td>~10~<td>not NO: ~10~, bearing pieces, [[m10]] min
<tr><td>~3~ to ~5~ Jan<td>Film, cut, put it online: <b>only after a parent's yes</b> (page ~3~)<td>here<td>
<tr><td>Wed [[go]] Jan<td><b>Conrad: go or no go,</b> with a parent. Hand in Thu [[pay]]<td>~3~<td>Sand day fixed and no toy, no pram? <b>~cart_1_deck~</b> Thu, <b>~cart_2_wheels~</b> Fri (folder test_cart, build it with BUILD_SHEET.pdf there)
<tr><td>Sun [[sandday]] Jan<td>Sand, only with dry sand, a car and an adult. Else free<td>~12~<td>
<tr><td>Wed [[dia]] Jan<td><b>Hand in Diamond.</b> It must say submitted: screenshot<td><td></table>
<p><b>Garden not possible?</b> It needs the cable plans, an adult for the whole morning, no rain, under [[hot]] °C. <b>Take the next morning that has all four, also ~1~, ~2~ or ~3~ January. Then it comes first,</b> the dart waits. Days not in the list are free. A bad day: only the first thing. The calendar page counts if it says another day.</p>
<p><b>What do you hand in, and where?</b> That stands on the official page of each competition. Read both with a parent before [[before]] January.</p>
<p><b>Look for these at home now:</b> [[salt]] kg of salt (or sugar, dry sand), a tin [[tl]] x [[tw]] x [[td]] cm, a nail [[rod]] mm thick, [[wirem]] mm steel wire, cord (page ~2~). <b>No luggage scale:</b> a stick shows the kilos (envelope ~1~, sheet ~06b~).</p>
<p><b>Write</b> = three things about the last test: what we asked, what came out (the number), what we do not know. <b>After each test: photo of the filled page into the chat.</b> Nobody has done any of this before. A bad answer is a result.</p>
<p><b>Film:</b> each page says which shot (a letter). Phone sideways, on a stand, a card with the date first. Every try, also bad ones. Film day: <b>A</b> the dart in your hand, <b>C</b> the bearing pieces (NO: leave it out), <b>M</b> you say what does not work yet, <b>N</b> your names. <b>Never in the picture:</b> school, street, faces without a yes.</p>
<p class=w>Not now, whatever happens: no motor with a battery, no battery in the dart, no spring, no black parts.</p>""", "docs/student, six envelopes")

P("Safe: read once, lies there on every test day", """
<table class=two>
<tr><td><b>Never alone.</b> Somebody is near. Phone with you.<td><b>Glasses on</b> when you pull, hammer, cut, clip wire, solder.
<tr><td><b>Before anything goes into the ground:</b> an adult opens byda.com.au and shows the spot, [[line]] m from every likely line. Not deeper than [[deep]] cm before that. Or a bucket of soil.<td><b>Pulling: nobody in line with the cord.</b> Never the cord round a hand. Your ~1~ mm line, never nylon, no elastic. No line? A cord of which ~2~ m get less than [[cordcm]] cm longer at [[cord5]] kg. Nothing behind you. Who watches: [[away]] m away.
<tr><td><b>Over [[adult]] kg: an adult is there,</b> and a small towel hangs over the middle of the cord.<td><b>White plastic, a crack, a cord that frays:</b> cord slack, stop, write it down.
<tr><td><b>Outside from [[am]] to [[am2]] in the morning, or after [[pm]].</b> Hat, sun cream, water. [[hot]] °C or more: not today.<td><b>Points are sharp:</b> the other hand is never in front. Knife: cut away from your hand. Hammer: nobody else within reach.
<tr><td><b>Printer: somebody is at home and awake until the print ends.</b> Big plates start at [[seven]] in the morning. The others: page ~1~ says how long, start them so that they end before you sleep. Smoke alarm in the room.<td><b>Soldering iron:</b> only in its stand, window open, an adult knows. Plug out at the end.
<tr><td><b>Your own garden, or ask the owner first.</b> Fill every hole, take all plastic home.<td><b>Stopping is a result.</b> Anybody may shout "Stop". Thunder, tired arms, strangers: stop.</table>
<h2>Stop here</h2><table class=stop><tr><th>What<th>Stop at
<tr><td>Drill, your push<td><b>[[handmax]] kg</b>
<tr><td>Drill, pulled out with the scale<td><b>[[dpull]] kg</b>
<tr><td>Rod or nail, pressed in<td><b>[[rodstop]] kg</b>
<tr><td>Garden: sticks and screw<td><b>[[big]] kg</b>
<tr><td>Sand: cart. When a helper turns the wheels<td><b>[[cartsand]] kg. [[turned]] kg</b>
<tr><td>Sand: scoop<td><b>[[scoop]] kg</b></table>
<h2>If it happens</h2><table class=two>
<tr><td><b>Battery swells, hisses, smokes</b><td>Do not touch it. Everybody out, door closed, <b>~000~</b>
<tr><td><b>Gas smell, sparks, a cut cable</b><td>Far away first, then <b>~000~</b>
<tr><td><b>Hot and confused</b><td><b>~000~.</b> Shade, cool with water
<tr><td><b>Burn</b><td>[[burn]] minutes under cool running water. No ice
<tr><td><b>Something in the eye</b><td>Do not rub, do not pull it out. Hospital
<tr><td><b>Dirty deep cut</b><td>Wash, cover, ask a doctor the same day about tetanus
<tr><td><b>Snake bite</b><td><b>~000~.</b> Keep still, pressure bandage, do not wash it</table>""", "envelope 1, sheet 3 (small tests card)")

P("For a parent", """
<p>Your child tests parts of an anchor for a stuck rover. <b>There is one plastic test anchor. Nothing has been fired. No battery is in it.</b> The sums come from the project and an AI tool, no expert has checked them. <b>In these three weeks there is no spring and no shot.</b> Steel springs in the house stay in your cupboard. You can stop it at any time.</p>
<h2>This week, about an hour</h2>
<ol><li><b>Did your child write to the Conrad organiser</b> about the help of the AI tool? Without a yes there is no Conrad.
<li><b>Show a spot</b> without pipes or cables. Or a bucket of soil.
<li><b>Open byda.com.au</b> today, it needs some days. Before you know what lies there: nothing deeper than [[deep]] cm, only buckets, and the garden waits.
<li><b>Read page ~2~.</b> Then the letter to the police (envelope ~1~, sheet ~8~). You sign it. Unsure? Ask a lawyer first.</ol>
<h2>When you are needed</h2><table class=plan><tr><th>Day<th>What<th>You
<tr><td>Sat [[bed1]], Sun [[bed2]] Dec<td>Drill in a bed one spade deep, a thin rod in the soil<td>show the spot. No plans yet: only a bucket
<tr><td>Mon [[g1]], Tue [[g2]] Dec, early<td>Garden: [[pulls]] pulls a morning, up to [[big]] kg<td><b>there all the time, about [[ghours]] hours.</b> You work? Then the next free morning, also ~1~ to ~3~ January. Glasses on. In the evening one more person, [[evening]] minutes, reads the films
<tr><td>Sat [[dartday]] Jan<td>The dart is put together, with a knife and a hot iron<td>at home
<tr><td>Wed [[go]] Jan, evening<td>Conrad, go or no go<td>decide with them
<tr><td>Sun [[sandday]] Jan, early<td>Sand: a stuck cart, up to [[cartsand]] kg<td><b>there all the time, about [[shours]] hours</b>
<tr><td>On printing days<td>Printer runs, big prints from [[seven]] in the morning<td>somebody is at home and awake until it ends</table>
<h2>Decide</h2>
<p><b>Conrad costs US$[[usd]].</b> Six questions on [[go]] January, one bad answer means no: Is the page in order? Did the organiser say yes to the AI help (no answer = no)? Is all there, and their own work? Two real tests? Can everyone explain it? Do you pay? Diamond costs nothing. Read both sets of rules before [[before]] January, also what a parent must sign.</p>
<p><b>Before [[before]] January:</b> yes or no to face, voice and name in a film online. All drawings already stand open on the internet: ask for the link, look for names, an address, a school.</p>
<p><b>Buy nothing for the launcher</b> (about A$[[buy]]) before the police have answered. It may count as a firearm or a weapon, we do not know. The dart flies with up to [[joule]] joules, over [[times]] times what a hard toy dart may have: it can blind an eye.</p>
<p class=w>The big flat battery of the project is never plugged in or charged without you. It swells, hisses or smokes: do not touch it, everybody out, close the door, call ~000~.</p>""", "envelope 1, sheet 1")

DR = lambda name, extra="": f"<tr><th>{name}" + f"<td><i></i> mm<br><s></s> going{extra}" * 3
P("Drill by hand. Two short visits: ordinary ground, dug bed", """
<div class=r><img src='docs/build/today/bite.png' style='max-height:62mm'></div>
<p><b>Question: does the drill pull itself in?</b> One big pointed screw of the plastic dart (<b>by hand,</b> support on it? Pull it off first), kitchen scale, cardboard, ruler, luggage scale, ~1~ m of cord, phone, glasses, garden glove. The sheet says [[sheetmin]] minutes. With film and all ~12~ tries plan ~1~ to ~2~ hours, the rest may wait for another day.</p>
<p class=f><b>First your guess, before the drill touches the ground.</b> At [[push]] g in ordinary ground, how many of ~3~ go in? <i></i> Date, time, initials: <i class=l></i></p>
<ol><li><b>Which way?</b> Look at the dents on the thick end: two = turn right, one = turn left. "WRONG way round" is the other way, on purpose.
<li><b>Learn the push:</b> cardboard on the scale, scale to zero, press the point on it until it shows [[push]] g. Again for [[push3]] kg. (The ~300~ g in the picture: leave them out.) <b>Never more than [[handmax]] kg.</b>
<li><b>One try:</b> lean the drill about [[lean]] degrees, push along it, turn slowly, always the same push, [[turns]] turns. "Flat": only about [[flat]] degrees. New spot, [[apart]] cm away (bucket: stir, same spot). A stone? That try again. The point snaps? That try does not count, take the other drill, it turns the other way.
<li><b>Write mm</b> along the drill at [[turns]] turns. Tick "going" if it was still going deeper, or is all the way in (about [[full]] cm). <b>No cable plans yet: at [[deep]] cm stop, that is enough and a yes.</b>
<li><b>Where it says kg:</b> leave the drill in. Cord round it right at the ground, pull level and low, about [[dsec]] seconds, on the side the point looks to. Write the highest number. It falls over by itself: ~0~. Stop at [[dpull]] kg, or when it has moved [[dmoved]] cm.
<li>Mix the lines, draw lots. Fingers tired? Rest. Film every try, ruler in the picture: shots <b>D</b> ([[push]] g), <b>E</b> ([[push3]] kg), <b>L</b> (your hand writes).</ol>
<table class=form><tr><th>Ordinary ground (not dug)<th>try ~1~<th>try ~2~<th>try ~3~""" + DR("[[push]] g, leaning", "<br><i></i> kg") + DR("[[push]] g, leaning, <u>WRONG way round</u>") + DR("[[push3]] kg, leaning", "<br><i></i> kg") + DR("[[push]] g, flat") + """
<tr><th colspan=4 class=g>Another day: a bed, dug that day, one spade deep. No cable plans? A bucket of loose soil, stir it after every try""" + DR("[[push]] g, leaning") + DR("[[push3]] kg, leaning") + DR("[[push]] g, flat") + """</table>
<p><b>One try is a yes:</b> past [[yes]] cm and still going. <b>A no:</b> under [[no]] cm. All else is neither. Then page ~5~.</p>""", "envelope 1, sheets 4, 5 and 6")

P("Which door? Lay page 4 beside this page", """
<p><b>~1~. Is it YES? ~2~. If not: is it NO? ~3~. A line of ordinary ground still empty: no door yet, do it first. ~4~. Else it is HALF.</b> Not YES, and one try with [[push3]] kg got to [[no]] cm or more: HALF, you need no bed. Not YES, all tries with [[push3]] kg under [[no]] cm, but the bed not done: no door yet.</p>
<table class=door><tr><th><th>YES<th>HALF<th>NO
<tr><th>You see<td>[[push]] g, ordinary ground: <b>leaning</b> at least ~2~ of ~3~ yes <b>AND flat</b> at least ~2~ of ~3~ yes <b>AND</b> leaning at least [[deeper]] cm deeper than the WRONG way (middle one of three)<td><b>Not YES and not NO.</b> Only with more push. Only in the dug bed. Leaning yes, flat no. Stops between ~1~ and ~2~ cm. WRONG way as deep: your hand did it<td>[[push3]] kg: <b>all ~3~</b> in ordinary ground <b>AND all ~3~</b> in the bed under [[no]] cm. Right way round? Point whole?
<tr><th>It means<td>One drill in your hand gets in. Not yet: the dart holds. Pull number under [[weak]] kg at ~5~ cm deep: it goes in but does not hold<td>The push is missing: the dart has only about [[dart]] g for each drill. It stays HALF, whatever the next tries say<td>This drill does not get into your soil. The dart as it is cannot anchor here. You tested the guess, that is what a test is for
<tr><th>Page ~6~, drill again<td>~10~ leaning, ~10~ flat, [[push]] g. Fewer than [[few]] of ~10~ in one line: HALF<td>The lowest push that said yes, ~10~ times, in the ground where it said yes ([[push]] g only in the bed: then in the bed). No yes at all: [[push3]] kg in the bed. Your hand did it: [[push]] g, ~5~ right way, ~5~ WRONG way<td>The other drill, a second place, [[push3]] kg: ~5~ in ordinary ground, ~5~ in the bed. One gets to [[no]] cm: HALF
<tr><th>Print<td>Spares for the garden. Later the bearing pieces<td>Spares. Four drill ends. Later the bearing pieces<td>Spares. Four drill ends. Nothing of the launcher
<tr><th>Tell an adult<td>"One drill, by hand, went in. The motor and the whole dart are not tested."<td>"It goes in with __ g in __ ground, not with __ g in __ ground. We build nothing on it yet."<td>"It did not go in, 0 of __ times. Now we measure why."
<tr><th>The film says<td>"It went in __ of ~10~ times." Never: "The anchor works."<td>"It went in here, __ of __, and not there, __ of __." Always both<td>"It did not go in, 0 of __ times." Leave out shot C</table>
<p class=w>Behind every door: both garden mornings. No motor, no battery, no winch, no black parts before both competitions are handed in.</p>
<p>Shot <b>I</b>: your best failure, whole, not cut. Rain stopped the test and you must choose? Work as HALF until it is done.</p>""".replace("0 of __", "~0~ of __"), "envelope 2, sheets 1 to 4")

TEN = lambda a: "<table class=form><tr><th>" + a + "".join(f"<th>~{i}~" for i in range(1, 11)) + "".join(f"<tr><th>{r}" + "<td><br>" * 10 for r in ("push, g", "mm at [[turns]] turns", "going? yes / no")) + "</table>"
RODF = lambda a: "<table class=form><tr><th>" + a + "".join(f"<th>~{i}~" for i in range(1, 11)) + "<tr><th>[[r1]] mm, kg" + "<td><br>" * 10 + "<tr><th>[[r2]] mm, kg" + "<td><br>" * 10 + "</table>"
P("Drill again, then: why? A nail and the kitchen scale", """
<p><b>Drill again:</b> your door on page ~5~ says which push, which ground, how many. Everything else as on page ~4~.</p>""" + TEN("line ~1~").replace("</table>", "<tr><th>only pressed, mm" + "<td><br>" * 5 + "<td colspan=5>first ~5~ tries only</table>") + TEN("line ~2~") + """
<p><b>Is it the turning, or just your push?</b> After each of the first ~5~ leaning tries (door NO: the ~5~ in the bed), [[apart]] cm beside it (bucket: stir first): same drill, same push, as long as the turning took, but <b>do not turn</b>. [[pmin]] more minutes. Turning helps if the turned one is [[pdiff]] mm deeper every time.</p>
<p>Which ground, leaning or flat? Line ~1~: <i class=l></i> Line ~2~, only door YES and NO: <i class=l></i></p>
<h2>The nail</h2>
<div class=r><img src='docs/next_version/soil_hardness/nail_test.png' style='max-height:40mm'></div>
<p><b>You need:</b> a long nail about [[rod]] mm thick, point filed flat. Tape rings [[r1]] and [[r2]] mm from the filed end. A board with a hole half through. Kitchen scale up to [[rboard]] kg, luggage scale. <b>Deeper than [[deep]] cm: only when the cable plans are there and an adult has shown the spot.</b> Not yet? Only the [[r1]] mm ring today, the other in the break of the first garden morning. Glasses, a glove. Outside only early or late.</p>
<ol><li>Scale and board together weigh: <i></i> g.
<li>Nail upright, board on it, scale on the board, set to zero. Press slowly. Read when each ring reaches the ground. It sinks by itself: write ~0~. <b>Stop at [[rodstop]] kg,</b> write "[[rodstop]]+". Nothing under your hand but the scale.
<li>At the first [[rout]] spots: hang the luggage scale on the nail with a loop of cord, pull it straight out, read at both rings.
<li><b>[[spots]] spots,</b> [[spotcm]] cm apart, where the drill was. Stone: new spot. Bent nail: new nail. A bucket is too small for this: no bed, no bed table.</ol>""" + RODF("ordinary ground") + RODF("bed (door HALF, NO)") + """
<p>Pulled out, kg, at [[r2]] / [[r1]] mm: spot ~1~: <i></i> / <i></i> &nbsp; spot ~2~: <i></i> / <i></i> &nbsp; spot ~3~: <i></i> / <i></i></p>
<p><b>What it says</b> (calculated, after own weight and rubbing): under [[rgood]] kg the drills will probably go in, from [[rbad]] kg on they do not. We work it out from your photo. Shot <b>H</b>: nail and scale. Then pack for the garden, page ~7~.</p>""", "envelope 2, sheet 5")

P("Garden morning, both days: pull three pieces out", """
<p><b>Question: does a turned screw hold more than a hammered stick?</b> Two people, one of them an adult. [[pulls]] pulls a morning. Start at [[am]]~:00~. No adult, or alone: no pulls today.</p>
<h2>The evening before</h2>
<div class=chk><p><s></s> Printed <b>twice</b> (~01a~, [[gplate]] h [[gplatem]]): thick stick, long screw, middle stick. Brim off. <b>Without spares one crack ends the day.</b><p><s></s> Cable plans there, adult and place agreed.<p><s></s> Is the ground dry? <b>Pour [[water]] watering cans on it this evening.</b><p><s></s> [[twigs]] twigs. Slips with big numbers ~1~ to [[sticks]], and P. For day two about ~20~ more, never a number twice.<p><s></s> Two cords, [[cord]] m, a loop in each end (your ~1~ mm line, <b>no nylon</b>). <p><s></s> Phones charged. One films, one ticks [[minute]] a minute.<p><s></s> <b>Scale:</b> hang up a bottle, lift it a little: the number must fall. It stays? Switch hold off.</div>
<p><b>Pack:</b> pieces and spares, cords, small towel, luggage scale, board with a ruler taped on, screwdriver, hammer, block of wood, old cloth, spade, [[bottle]] litres of water, glasses for everyone, gloves, hat, water, sun cream, plasters, page ~2~, page ~8~ on a hard board, two pens. In a plastic bag of its own: the spare battery for the scale. One more bag against rain.</p>
<div class=r><img src='docs/next_version/anchor_tests/img/how_upright.png' style='max-height:27mm'></div>
<h2>The morning</h2>
<ol><li><b>Thumb:</b> goes in several cm with a good push = settled soil. Only a dent, full of roots = firm lawn. <b>Only a fingernail marks it: not here, another place.</b>
<li>Short twigs, laid flat: [[twigs]] places, [[gap]] cm apart. Begin at the far side, never walk through the field. Day two: the patch beside it.
<li>Hang up [[bottle]] litres: the scale must show about [[bottle]]~.0~ kg.
<li><b>Practice pull (slip P)</b> with the thick stick, the piece in the picture: shots <b>F</b> and <b>G</b>. Does not count.
<li><b>[[rounds]] rounds.</b> One round = each piece once, order as on page ~8~. Break after three. Day two, rounds [[eleven]] and [[r12]]: one more pull, thick stick in a fresh hole: screw in, screw out, stick in.</ol>
<p class=w><b>One pull.</b> New place. Stick: by hand until it stands, then hammer, wood on top, down to its ring. Screw: turn clockwise until a pencil fits under the head. Loop round the groove, towel over the cord, scale flat on the board, <b>shows ~0.0~</b>. Slip and ruler in the picture, <b>not the piece</b>. Kneel beside the board, never behind it. <b>Pull level, ~1~ cm every [[ticks]] ticks,</b> until it comes out. Helper writes slip number and how it ended. Wipe, look for a white line: that piece is finished.</p>
<h2>If</h2>
<p><b>Stop at [[big]] kg:</b> "limit". Cord off first, then dig the stick out or turn the screw back. Never yank. <b>A piece breaks:</b> cord slack, write "broke", dig out every bit, take the spare, <b>start a whole new round</b>. No spare: the day ends. <b>Stone, cord slipped, scale went off or not at ~0.0~:</b> write it down, the whole round again with new slip numbers. <b>Never leave a pull out because it looks odd. Never split a round.</b> <b>Rain or thunder:</b> stop at once. After [[late]]~:15~ no new round. Three rounds today and three another day is fine. After rain wait until the thumb feels like before. Fewer than [[nofive]] rounds in all: no result.</p>""", "envelope 2, sheets 6 and 8")

GR = lambda k: f"<tr><td><b>~{k}~</b><br>order:" + "<td>no. <i></i><br><i></i> kg<br>out limit broke stone other" * 3
P("Garden form. Print it twice, one for each morning", """
<p>Date <i class=l></i> Day one / day two &nbsp; Last rain about <i></i> days ago &nbsp; Soil: settled soil / firm lawn / dug bed / sand</p>
<p>Your guess before the first pull, any number from ~0~ to ~20~ kg: thick stick <i></i> long screw <i></i> middle stick <i></i></p>
<p><b>Order:</b> throw a die for each round, write it in. ~1~ thick long middle, ~2~ thick middle long, ~3~ long thick middle, ~4~ long middle thick, ~5~ middle thick long, ~6~ middle long thick.</p>
<table class="form big"><tr><th>Round<th>Thick stick<th>Long screw<th>Middle stick""" + "".join(GR(f"{k} or {k + 6}") for k in range(1, 7)) + GR("again, round __") + GR("again, round __") + GR("again, round __") + """</table>
<p>Day two, stick in the screw's hole: round [[eleven]]: no. <i></i> <i></i> kg &nbsp; round [[r12]]: no. <i></i> <i></i> kg</p>
<h2>The evening, about [[evening]] minutes</h2>
<ol><li><b>In the garden the kilos stay empty.</b> Only slip number and how it ended. "Other": the scale went off, the cord slipped. A round left over from day one comes first on day two.
<li>Somebody who was <b>not</b> there and does <b>not</b> see this form watches the films and writes for each slip: the highest kg in the first [[first5]] cm, and "counts", "jerk" or "stone".
<li>Only then copy the kilos to the slip numbers. "Jerk" or "stone" does not count. Nothing else is taken out.
<li>Photo of both pages into the chat, the same day.</ol>
<p><b>The answer comes after round [[r12]], not earlier.</b> Do not stop because it looks clear. Never got to [[r12]]? Send what you have and say how many rounds.</p>""".replace("~again, round __~", "again, round <i></i>"), "envelope 2, sheets 7 and 9")

W8 = [("turning", "blocked")] * 3 + [("blocked", "turning")] * 2 + [("turning", "blocked")] + [("blocked", "turning")] * 2
P("Kitchen table: does a stuck cart come out easier when its wheels turn?", """
<div class=r><img src='docs/next_version/wheel_test/img/setup.png' style='max-height:34mm'></div>
<p>One evening. <b>You need:</b> the small cart and scoop (print ~04~), a tin at least [[tl]] x [[tw]] x [[td]] cm inside, about [[salt]] kg of dry table salt (sugar or dry sand works too), smooth thread, paper cup, kitchen scale, teaspoon, fork, ruler, tape, a stool with a towel under the cup, ~4~ screws, ~4~ bits of paperclip wire, coins. Nothing in the house? Free evening. <b>Glasses on, wire ends are sharp. No salt in the eyes. Do not eat it afterwards.</b></p>
<ol><li>Screw the wheels on so that they just turn. Tape coins on until the cart weighs [[cgrams]] g.
<li>On the bare table, thread to the cup: it rolls with less than [[roll]] g. More? Loosen the screws.
<li><b>Before each pull:</b> stir the salt to the bottom, smooth it, [[rim]] mm under the rim. Do not press.
<li>A wire through the small hole of each wheel blocks it. All four wires in, <b>also for "turning"</b>. Cart down, rear wheels [[back]] cm from the back wall, wiggle it in until the salt reaches the screws. <b>"Turning": now pull the wires out.</b> "Blocked": leave them in.
<li>Tin at the table's edge, tape the printed guide on its rim. Thread over it to the cup. Pour salt in slowly, a teaspoon each second. Stop when the cart has moved [[moved]] cm <b>or runs away</b>. Weigh the cup, that number counts. Over [[cupstop]] g: stop, write "over".
<li>Something went wrong? The whole round again. Never leave a round out.</ol>
<table class=form><tr><th>Round""" + "".join(f"<th>~{i + 1}~" for i in range(8)) + "<tr><th>first" + "".join(f"<td>{a}<br><i></i> g" for a, _ in W8) + "<tr><th>then" + "".join(f"<td>{b}<br><i></i> g" for _, b in W8) + """</table>
<p><b>What it says:</b> blocked higher in [[helps]] or [[wrounds]] rounds: turning wheels really help. Blocked divided by turning, middle one [[twice]] or more: worth as much as an anchor twice as strong.</p>
<h2>The small scoop: [[srounds]] pulls, then ~10~ drops. Tired? Another evening</h2>
<p>Same tin. Scoop on the salt [[start]] cm from the back wall, nose [[nose]] mm in, line end on the salt. Pour until it has moved [[way]] cm, runs away, or [[scup]] kg. It never dug in: write <b>S</b>. Shot <b>R</b>.</p>
<table class=form><tr><th>Scoop, g""" + "<td>~{}~: <i></i>".replace("{}", "{}") * 0 + "".join(f"<td>~{i}~: <i></i>" for i in range(1, 6)) + """</table>
<p>With salt [[slo]] to [[shi]] g: it digs in. Under [[slide]] g: it slides.</p>
<p><b>Then ten drops of the small SHARP scoop,</b> file ~small_scoop_sharp_PLA~ (folder scoop_edge), [[dprint]] minutes to print, no filing. <b>They come before the big scoop is printed ([[dhours]] hours).</b> Same tin and guide. Cup and salt together weigh [[dcup]] g. Stir and smooth before every drop. A die says which side looks down: ~1~ nose, ~2~ flat blade, ~3~ hoop, ~4~ left, ~5~ right, ~6~ rear edge. Let it fall from [[d1]] cm close to the far wall. Pull the thread slowly until the scoop has moved [[dpullcm]] cm. Hang the cup on, wait until it is still, pen mark on the thread at the guide, count to ten. <b>Bitten = the mark moved less than a finger's width.</b> Upside down: never a bite. It hit a wall: again.</p>
<table class=form><tr><th>Bitten? Tick<th>~1~<th>~2~<th>~3~<th>~4~<th>~5~<th>~6~<th>~7~<th>~8~<th>~9~<th>~10~<tr><th>dropped<td><td><td><td><td><td><td><td><td><td><tr><th>set by hand<td><td><td><td><td><td><td><td><td><td></table>
<p><b>[[dyes]] or more of ~10~: print the big scoop,</b> ~middle_scoop_sharp_PLA~, after both competitions. Fewer: ten more, set down by hand, nose ~5~ mm in. [[dyes]] or more now: print it too. Still fewer: envelope ~3~, sheet ~12~, or do not print it.</p>""", "wheel test sheet, and envelope 2, sheet 11, envelope 3, sheet 12")

ST = [("01", "Clean. Pull out all support, also the deep hole. Shot K"), ("02", "Drill onto its arm, paperclip through the small hole"), ("03", "Brass: ruler first, see below"), ("04", "Holder into the deep hole, one screw"), ("05", "Both round shafts in, [[out]] mm stay outside"), ("06", "Swing the arm, turn the drill. It catches? File the corner"),
      ("07", "Lower tray, then the upper one"), ("08", "Lid: down, then forward"), ("09", "Covers from the tail"), ("10", "Leg on from above"), ("11", "Sides: arm, six-sided piece, cap, screw"), ("12", "Swing the leg by hand, slowly. Shot B")]
P("At the table: the plastic dart, and two photo jobs", """
<h2>The plastic dart, almost ~3~ hours, or in parts</h2>
<p><b>No motors, no battery, no glue. Thumbs only, never a hammer.</b> Glasses on. Write L and R on drills, arms and caps: one dent = left, two = right. Two rolls of card stand in for the motors. It stops? Out again, file the shiny spot. <b>Clean it on [[bed1]] December, but stop after step ~1~: you still need the loose drill.</b></p>
<div class=grid>""" + "".join(f"<div><img src='docs/build/dart_one_evening/img/{a}.png'><b>~{int(a)}~</b> {t}</div>" for a, t in ST) + """</div>
<p><b>Brass inserts:</b> about [[brassok]] mm wide: melt five in at [[irontemp]] °C. About [[brassno]] mm wide: melt none, use tape, tell us. An adult is at home while the iron is on. <b>Tired after step ~6~ or ~9~? Good places to stop.</b> Something broke? Leave it out, build on, photo. The body broke? Stop.</p>
<p>Film the leg going over the nose with a card "moved by hand". Send what was too tight or too loose.</p>
<h2>Photo ~1~: five small things (~5~ minutes, first day)</h2>
<p>White paper. On it: steel ring bearing, two screws, two brass inserts, the small computer board, the motor driver. A ruler beside them. Phone straight above, [[photo]] cm. You measure nothing.</p>
<h2>Photo ~2~: the wiper motor in the white card</h2>
<div class=r><img src='docs/build/today/motor_in_card.jpg' style='max-height:33mm'></div>
<p>Motor <b>unplugged</b>. Steel cover off, keep its screws. Wipe the grease off the top edge and the white wheel. Lay it in the card, open side up, the four big corner holes stay free. No flash, no zoom, about [[photo]] cm, the whole card in every picture: <b>from above, from the left, from the front.</b> Do not move anything in between. Then the steel cover and its screws in the card, from above. The white wheel lifts out easily? One more, wheel upside down.</p>""", "envelope 3, sheet 1. Envelope 1, sheets 2 and 7")

P("Four drill ends. Only door HALF and door NO", """
<div class=r><img src='docs/next_version/drill_bite/plate/ends.png' style='max-height:52mm'></div>
<p><b>Question: does another end get in deeper?</b> Same push, same ground, side by side. <b>Early in the morning,</b> before you write. Too late? After [[pm]]. About an hour.</p>
<ol><li>The wire end: [[wire]] mm of [[wirem]] mm steel wire through the small hole, wind it round with the small loose part of the print. Glasses, cut ends fly. No wire? Leave WIRE out.
<li><b>All four turn right, like a clock,</b> also if your first drill turned left. Lean about [[lean]] degrees, [[eturns]] turns, as on page ~4~. Glasses, glove, never more than [[handmax]] kg.
<li><b>Which push?</b> Door HALF: [[push]] g. All four under [[no]] cm in round ~1~? Write it down, start again with [[e2]] g, then with [[push3]] kg. Door NO: start with [[push3]] kg.
<li><b>One round = every end once,</b> order from a cup. [[erounds]] rounds on ordinary ground. New spot each time, [[apart]] cm away. Stone: again.
<li>Film from the side with a ruler: shot <b>J</b>.</ol>
<p>Push: <i></i> g &nbsp; Date <i class=l></i> &nbsp; Write mm at [[eturns]] turns. Circle it if it was past [[yes]] cm and still going.</p>
<table class="form big"><tr><th>End""" + "".join(f"<th>round ~{i}~" for i in range(1, 6)) + "".join(f"<tr><th>{e}" + "<td><br><i></i> mm" * 5 for e in ("TODAY<br>(today's end)", "THIN", "LIPS", "WIRE")) + """</table>
<p>If you had to start again with more push, the first round before that: TODAY <i></i> THIN <i></i> LIPS <i></i> WIRE <i></i> mm at <i></i> g</p>
<p><b>What then?</b> One goes in? Door HALF: finish the rounds, that is all. Door NO: try it ~5~ more times with [[push]] g, the dart has no more: <i></i> <i></i> <i></i> <i></i> <i></i> mm. None goes in: write that, it is an answer too. Say "we tried new ends", not "we drew" them: the AI tool drew them. Say "we changed it" only if the new end got deeper. Then nothing more is built before both competitions are handed in.</p>
<p>A bent or cracked end: photo, write it down, go on without that one.</p>""", "envelope 2, sheet 10")

P("Sand morning: a stuck cart, wheels locked and free", """
<div class=r><img src='docs/next_version/which_ground/img/cart.png' style='max-height:46mm'></div>
<p>Only with <b>dry sand [[sdeep]] cm deep,</b> the owner says yes, <b>an adult is there all the time.</b> Start at [[am]]~:00~. <b>Question: how much easier does it come out when its wheels can turn?</b></p>
<p><b>Bring:</b> a cart with four easy wheels, about ~10~ cm high: a toy truck or a pram. With load <b>[[skg]] kg</b>. Nothing? The printed cart (page ~1~). Cord to tie the wheels to the frame (locked), luggage scale, [[cord]] m of your ~1~ mm line, <b>no nylon</b>, ruler, a stick with a mark at [[sway]] cm, spade, small towel, glasses, gloves, [[bottle]] litres of water, slips "locked" and "free" with the round on them, hat, water, page ~2~.</p>
<ol><li>Look for glass and wire in every lane. Lanes [[lanes]] cm apart.
<li>Hang up [[bottle]] litres: about [[bottle]]~.0~ kg. Lift it a little: the number must fall. It stays? Switch hold off.
<li>One practice pull, does not count.
<li><b>[[srounds5]] rounds, locked and free in each,</b> the slip from a cup says which one first. Fresh, loosened sand for every pull.
<li><b>Dig in the same way both times:</b> wheels locked, pulling cord low at the front, wiggle the cart in to the axles. <b>"Free": only now unlock the wheels.</b>
<li>Towel over the middle of the cord. Stand beside the cord. Pull level, ~1~ cm a second, at least [[sway]] cm. Write the highest kg. <b>Stop at [[cartsand]] kg,</b> or when the rear wheels lift: write the kg and "limit". That round is not divided, then all the others must be over ~1~.
<li>Stone, or something broke: the whole round again. Fewer than [[srounds5]] rounds: no answer. After round [[srounds5]] stop, good or bad. Fill all holes.</ol>
<p>Date <i class=l></i> Wheels <i></i> cm high, one is <i></i> cm wide &nbsp; Cart and load <i></i> kg</p>
<table class="form big"><tr><th>highest kg""" + "".join(f"<th>round ~{i}~" for i in range(1, 7)) + "".join(f"<tr><th>{e}" + "<td><i></i> kg<br>out limit" * 6 for e in ("LOCKED", "FREE")) + """</table>
<p><b>What it says:</b> divide locked by free in each round. Over ~1~ in at least [[swin]] of [[srounds5]] rounds, and [[helpm]] or more in the middle one: turning wheels help as much as an anchor half as strong again. Middle one = the two in the middle, added and halved.</p>
<p>Film every pull without a cut, slip, scale and ruler in the picture: shots <b>O</b> (locked) and <b>P</b> (free).</p>
<p><b>Want the big answer too?</b> A helper turns the wheels with sticks. That tells if a machine for a ~3~ kg rover is possible. It takes a dry run at home and one more pull in each round: the long sheet. There the stop is [[turned]] kg.</p>""", "envelope 3, sheets 8 and 9")

ONLY = PAGES; PAGES = []                                # what comes now is the one extra page: ONLY_DIAMOND.pdf. In RULES and VALUES it is page 13
P("Only Diamond? Lay this page on page ~1~", """
<p><b>All test pages stay as they are.</b> Only these lines of page ~1~ and page ~3~ change. Not in the list: as before. The calendar page counts if it says another day.</p>
<table class="plan days"><tr><th>Day<th>You do<th>Page<th>Printer
<tr><td>Wed ~30~ Dec<td>Salt, <b>and the drops of the small scoop</b><td>~9~<td>no toy with wheels? <b>~cart_1_deck~</b> (folder test_cart), [[jdeck]] h, from [[seven]] in the morning
<tr><td>Thu ~31~ Dec<td>as before. Then build the cart (docs/next_version/test_cart/BUILD_SHEET.pdf)<td>~11~<td>and then <b>~cart_2_wheels~</b>, [[jwheels]] h, from [[seven]] in the morning
<tr><td>Sat [[j1]]<br>or Sun [[j2]] Jan<td><b>Sand, first morning.</b> The dry day of the two. The other day: the plastic dart<td>~12~, ~10~<td>
<tr><td>~4~ to ~8~ Jan<td>Film. Rest of the dart. Free days<td>~1~, ~10~<td>drops passed on page ~9~? <b>~middle_scoop_sharp_PLA~</b> (folder scoop_edge), [[jscoop]] h, from [[seven]] in the morning
<tr><td>Sat [[j3]]<br>or Sun [[j4]] Jan<td><b>Sand, second morning: the scoop.</b> Below<td>here<td>
<tr><td>~11~, ~12~ Jan<td>Write. Cut the short film, put it online (a parent's yes first)<td>~1~<td>
<tr><td>Wed [[dia]] Jan<td><b>Hand in Diamond</b><td><td></table>
<p><b>Falls away:</b> the mail to the organiser, the ~6~ and ~7~ January lines, the US$[[usd]], the long film. <b>Film only shots A, D, G, I and N,</b> [[secs]] seconds at most. "After both competitions" on the other pages means: after Diamond is handed in. No motor, no battery before that. <b>But the big scoop comes now,</b> if the drops say so. An adult is there on both sand mornings, not on [[sandday]] January only. <b>Garden still open?</b> The sand comes first on its dry day, the garden on the next free morning.</p>
<h2>Sand, second morning: does the scoop hold more than the stuck cart?</h2>
<p>Place, rules, water bottle, towel and cord as on page ~12~. <b>No scoop, or the drops said no? Free day.</b></p>
<ol><li><b>At home:</b> knock the blobs off both front edges, no filing: about as thick as three sheets of paper. Tape on [[scoins]] g of coins near the nose, [[scoin2]] g on each side of the line end. Marks on the stick at ~60~ and [[slong]] cm.
<li><b>Five rounds of two pulls:</b> scoop and cart with <b>locked</b> wheels. A coin says which is first. Fresh, loosened sand each time.
<li><b>Scoop:</b> lay it down by hand on nose and line end, nose toward you. <b>Never drop or throw it.</b> Cord low and level. Pull [[slong]] cm, ~1~ cm a second. Write the highest kg <b>between ~60~ and [[slong]] cm</b>, from the film. It only slides on top: ~0~. <b>Stop at [[scoop]] kg.</b>
<li><b>Cart:</b> as on page ~12~, locked. <b>Stop at [[cartsand]] kg.</b>
<li>Stone, or something broke: the whole round again. After five rounds stop, good or bad. Fill all holes.</ol>
<table class="form big"><tr><th>highest kg""" + "".join(f"<th>round ~{i}~" for i in range(7, 12)) + "".join(f"<tr><th>{e}" + "<td><i></i> kg<br>out limit" * 5 for e in ("SCOOP", "CART, locked")) + """</table>
<p><b>What it says:</b> scoop, middle one of five, [[race]] kg or more: it stays in the race for a ~3~ kg rover. Under [[race]] kg: no scoop. Film every pull for the numbers, it is not in the short film.</p>""", "envelope 3, sheets 8 and 9")
ONLY, PAGES = PAGES, ONLY

RULES = [                                               # page, words on the thin page, long sheet, its words
    (1, "no battery in the dart", YES, "No battery cell ever goes into the plastic dart"), (1, "no motor with a battery", YES, "No motor, no battery today"), (1, "faces without a yes", "docs/report/FILMING_PLAN_2.md", "faces of people who did not say yes"),
    (2, "Never alone.", SAFE, "Never alone."), (2, "Glasses on when you pull, hammer, cut, clip wire, solder", SAFE, "Glasses on when you pull, hammer, cut, clip wire, solder"), (2, "an adult opens byda.com.au and shows the spot", SAFE, "an adult opens byda.com.au and shows the spot"), (2, "nobody in line with the cord", SAFE, "nobody in line with the cord"),
    (2, "Never the cord round a hand", SAFE, "Never the cord round a hand"), (2, "never nylon", SAFE, "never nylon"), (2, "small towel hangs over the middle of the cord", CARD, "Hang a small towel over the middle of the cord"), (2, "somebody is at home and awake until the print ends", SAFE, "Somebody is at home and awake until the print ends."), (2, "Smoke alarm in the room", SAFE, "Smoke alarm in the room"),
    (2, "Do not touch it. Everybody out, door closed, 000", SAFE, "Do not touch it. Everybody out, door closed, 000"), (2, "Far away first, then 000", SAFE, "Far away first, then 000"), (2, "Do not rub, do not pull it out. Hospital", SAFE, "Do not rub, do not pull it out. Hospital."), (2, "000. Keep still, pressure bandage, do not wash it", SAFE, "000. Keep still, pressure bandage, do not wash it."), (2, "ask a doctor the same day about tetanus", CARD, "ask a doctor the same day about tetanus"), (2, "only in its stand, window open", SAFE, "only in its stand, window open"), (2, "Stopping is a result", SAFE, "Stopping is a result."),
    (3, "no spring and no shot", PAR, "there is no spring and no shot"), (3, "Unsure? Ask a lawyer first", PAR, "Unsure? Ask a lawyer first."), (3, "never plugged in or charged without you", PAR, "is never plugged in or charged without an adult"), (3, "do not touch it, everybody out, close the door, call 000", PAR, "do not touch it, everybody out, close the door, call 000"), (3, "it can blind an eye", PAR, "it can blind an eye"), (3, "You can stop it at any time", PAR, "You can stop it at any time."), (3, "somebody is at home and awake until it ends", PAR, "Somebody is at home and awake until it ends"),
    (4, "two = turn right, one = turn left", BITE, "two = turn right, one = turn left"), (4, "always the same push", BITE, "always with the same push"), (4, "First your guess, before the drill touches the ground", TODAY, "sign sheet 4"), (4, "one spade deep", BITE, "one spade deep"), (4, "Leave the drill in", PULL, "Leave the drill in."), (4, "on the side the point looks to", PULL, "Stand on the side the point looks to"), (4, "garden glove", BITE, "garden glove on the other hand"),
    (5, "leaning at least 2 of 3 yes AND flat at least 2 of 3 yes", DOOR, "leaning at least 2 of 3 are a yes, AND flat at least 2 of 3 are a yes"), (5, "all 3 in ordinary ground AND all 3 in the bed under 1 cm", DOOR, "all 3 tries in ordinary ground AND all 3 in the dug bed stay under 1 cm"), (5, "WRONG way as deep: your hand did it", DOOR, "The WRONG way goes as deep: your hand did it"), (5, "no door yet", DOOR, "no door yet"), (5, "10 leaning, 10 flat, 150 g", DOOR, "10 leaning, 10 flat, 150 g"), (5, "5 in ordinary ground, 5 in the bed", DOOR, "5 in ordinary ground, 5 in the bed"), (5, "5 right way, 5 WRONG way", HALF, "150 g, 5 times the right way and 5 times the WRONG way"),
    (5, "Not deeper" if 0 else "No motor, no battery, no winch, no black parts before both", DOOR, "No motor, no battery, no winch, no black parts before both hand-ins"), (6, "do not turn", BITE, "but do not turn."), (12, "added and halved", SAND, "added and halved"), (6, "Nothing under your hand but the scale", NAIL, "nothing under your hand but the scale"), (6, "It sinks by itself: write 0", NAIL, "It sinks by itself? Write 0."), (6, "Stone: new spot", NAIL, "take a new spot"),
    (7, "Without spares one crack ends the day", GAR, "without spares one crack ends the day"), (7, "No adult, or alone: no pulls today", GAR, "No adult: no pulls."), (7, "until a pencil fits under the head", GAR, "clockwise until a pencil fits under the head"), (7, "never behind it", GAR, "never behind it"), (7, "not the piece", GAR, "not the piece"), (7, "start a whole new round", GAR, "start a whole new one"), (7, "Never leave a pull out because it looks odd", GAR, "Never leave a pull out because its number looks odd"), (7, "Never split a round", GAR, "Never split a round"), (7, "Only a fingernail marks it: not here", GUIDE, "Only a fingernail marks it"), (7, "the number must fall", GAR, "The number must fall again"), (7, "no nylon", GAR, "no nylon, no elastic"), (7, "wood on top", GUIDE, "wood on top"),
    (8, "In the garden the kilos stay empty", GAR, "The kilos stay empty until the evening."), (8, "1 thick long middle, 2 thick middle long, 3 long thick middle, 4 long middle thick, 5 middle thick long, 6 middle long thick", GAR, "1 = thick, long, middle; 2 = thick, middle, long; 3 = long, thick, middle; 4 = long, middle, thick; 5 = middle, thick, long; 6 = middle, long, thick"), (8, "Nothing else is taken out", GAR, "nothing else is taken out"),
    (9, "also for \"turning\"", WHEEL, "All four wires in, also for \"turning\""), (9, "a teaspoon each second", WHEEL, "a teaspoon each second"), (9, "Never leave a round out", WHEEL, "Never leave a round out"), (9, "No salt in the eyes. Do not eat it afterwards", WHEEL, "Do not eat the salt afterwards"),
    (9, "Bitten = the mark moved less than a finger's width", DIG, "Bitten = the mark has moved less than a finger's width"), (9, "1 nose, 2 flat blade, 3 hoop, 4 left", DIG, "1 nose, 2 flat blade, 3 hoop, 4 left"), (9, "do not print it", DIG, "Fewer: do not print it"), (10, "Thumbs only, never a hammer", DART, "Thumbs only, never a hammer"), (10, "one dent = left, two = right", DART, "One small dent on the drill = left, two = right"), (10, "melt none, use tape", DART, "melt none and use tape"), (10, "Tired after step 6 or 9? Good places to stop", DART, "Tired after step 6 or 9? Good places to stop"), (10, "Do not move anything in between", TODAY, "Do not move anything in between"), (10, "Motor unplugged", MOT, "Unplug the motor from everything"),
    (11, "All four turn right, like a clock", ENDS, "All drills here turn right, like a clock"), (11, "One round = every end once", ENDS, "One round = every end once."), (11, "Door NO: start with 1 kg", NO, "start with 1 kg,"), (11, "Glasses, cut ends fly", ENDS, "Glasses on, cut ends fly."), (11, "All four under 1 cm in round 1", HALF, "In round 1 all four under 1 cm?"),
    (12, "an adult is there all the time", SAND, "An adult is there."), (12, "\"Free\": only now unlock the wheels", SAND, "only then pull the pins out"), (9, "or runs away", WHEEL, "or runs away"), (9, "sugar or dry sand works too", TABLE, "Dry sand or sugar also works"), (6, "only when the cable plans are there", PAR, "Nothing deeper than 5 cm in the ground before byda.com.au"), (13, "Never drop or throw it", SAND, "never drop or throw it"), (13, "It only slides on top: 0", SAND, "It only slides on top: write 0"), (13, "After five rounds stop, good or bad", SAND, "After five rounds stop, good or bad"), (13, "between 60 and 120 cm", SAND, "Write the highest kg between 60 and 120 cm"), (13, "the whole round again", SAND, "the whole round again"), (12, "or when the rear wheels lift", SAND, "or when the rear wheels lift"), (12, "the whole round again", SAND, "the whole round again"), (12, "Fill all holes", SAND, "Fill the holes"), (12, "no nylon", SAND, "no nylon")]
