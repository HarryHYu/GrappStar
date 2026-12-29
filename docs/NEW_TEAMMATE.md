# New here? One hour that counts

**What this is.** A rover whose wheels only spin is stuck. GrappStar is a student's design for getting it out: the rover throws a small anchor on a line, the anchor screws into the ground, and the rover winds itself toward it. It is also a project about checking our own sums and saying where they were wrong. **By those sums, this machine cannot free a small rover from sand,** so it is a test bench for the idea.

![The idea, drawn by computer: a dart flies on a line, drills in, and the rover winds itself to it](media/front_loop.webp)

*A computer picture, not a film of anything real.*

**True today:** nothing has been thrown, drilled or pulled. There are sums, simulations, drawings and programs, and two darts printed in plastic that have never flown or drilled. The launcher is only drawn.

## Pick one. Each takes about an hour, needs no printer and asks nobody for permission.

When you are done, give what you made to the person who showed you this page. A result that says "no" or "I could not" counts as much as a "yes".

### You build things: how high may a tow rope be?
- **Open:** [TIP_SHEET.pdf](../testkit/tip_test/TIP_SHEET.pdf)
- **You need:** a toy car of about 300 g, a kitchen scale, cardboard, string, tape, a pen, a bottle of water, a few books.
- **Do:** pull the car by a string until its back wheels lift. Write your guess **before** each pull. No printer: read the sheet on the phone and copy its table onto paper. Leave out its last box, the phone page.
- **You end with:** a filled table and one photo of your set-up. Nobody has done this test yet.

### You write or film: say it in 60 seconds
- **Open:** [the short report](report/short/SHORT_REPORT.md) (read the first screens, not all of it)
- **Do:** write what the project is in your own words, at most 130 words. Never write that something works or was tested: it was not. Then say it to your phone's camera. No face needed; do not post it anywhere.
- **You end with:** your text, the clip, and **three sentences from the report that you did not understand** (those are worth as much as the clip).

### You program: break the warning
- **Open:** [stuck_alarm.py](../jetson_smart/stuck_alarm_kit/stuck_alarm.py), about 55 lines, and [the drives that still fool it](../jetson_smart/stuck_alarm_kit/TRICKY.md)
- **Do:** it gets two numbers ten times a second (wheel speed, real speed) and warns when the rover digs itself in. Four drives still fool it, because two numbers are not enough. **Choose one cheap third number** (motor current, tilt, a second wheel, what you like), write your rule in words or in Python, and then **break your own rule**. Nobody has solved this here.
- **You end with:** your third number, your rule, which of the four drives it cures and which not, and one new drive that fools *you*. Reading and writing on a phone is enough.

### You like maths: check a sum we lean on
- **Open:** [WHY_BACK.md](report/paper/where_it_helps/why_back/WHY_BACK.md)
- **Do:** it uses *pull ÷ load = tan(half the contact angle)* for a wheel sunk by a depth z. Draw the wheel, show that this is √(z ÷ (2R − z)) (hint: cos θ = 1 − z/R, and tan(θ/2) = sin θ ÷ (1 + cos θ)), and check the values for z = 0.1 R, 0.2 R and 0.4 R in its table. Then: the sum was made for a wheel going **forward**. What could be different for a wheel going back in its own track?
- **You end with:** a photo of your working and three lines on what you do not believe. Nobody has measured the backwards case.

### You talk to people: ask someone who has been stuck
- **Open:** [what we think happens](report/paper/where_it_helps/why_back/WHY_BACK.md#what-we-think-happens-only-the-extra-depth-counts)
- **Do:** find one or two adults **you already know** who have had a car stuck in sand, mud or snow. Ask: What did you try first? Did backing out work? How deep were the wheels, and was there a track behind them? What finally got you out? What would you never do again?
- **You end with:** half a page of their answers, with no names. Stories are not measurements, but they can show what our sums forgot.

## More, when you want it

[What can I test today?](../testkit/README.md) · [The camera that notices you are stuck](../jetson_smart/TONIGHT.md), if there is a Jetson and a webcam on a table. Anything with a motor, a battery, a spring or a throw is **not** for a first day and never without the adults of the project.
