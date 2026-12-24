# The desk demo: 20 minutes, only the Jetson and the webcam

No soldering, no launcher, no battery, no dart. The program **pretends** that the rover's wheels turn. The camera then decides if the rover really moves.

**You need:** Jetson with its monitor and keyboard, the webcam, a blanket or cloth **with a pattern**, a book or a small trolley.

**1. Get it (3 min).** Close the operator page if it is open.

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
cd ~/GrappStar
cd jetson_smart
```

**2. Put it up (5 min).** Blanket flat on the table. Webcam on the book, lens **20 cm** above the blanket, looking forward and a little **down** (about 20 degrees). The blanket fills at least the lower half of the picture. Light on.

**3. Start.**

```bash
python3 start.py demo
```

**4. Play (5 min).**

| You do | It should say |
|---|---|
| nothing, camera stands still | LOOK, then **STUCK** (red) after about 2 s |
| push the book slowly and evenly forward, a hand's width each second | **MOVING** (green), yellow arrows |
| stop pushing | first **DIGGING IN** (orange), then **STUCK** after about 2 to 4 s |
| cover the lens with your hand | **CANNOT TELL** (grey) after about 1 s |

Click into the picture first. Then `q` ends, `f` switches full screen.

**5. Film it (5 min).** Phone level, monitor **and** hand with the camera in the picture. Push 5 s, stop 5 s, push again. Say: "The wheels are only pretended. The camera is real."

**6. Write down:** did it ever say STUCK while you pushed? MOVING while it stood still? How often out of 10?

| If | Then |
|---|---|
| NO CAMERA | USB plug out and in again. Other camera programs closed. It keeps looking by itself |
| the wrong camera | `python3 start.py demo --camera 1` (or 0, 2) |
| CANNOT TELL all the time | more light, a cloth with more pattern |
| STUCK while you push | push faster, or tilt the camera lower. Other height? Add `--height 0.12` |
| "I find no monitor" | type it on the Jetson's own screen, not over ssh |

**Honest:** tested on another computer with drawn and recorded videos, **never with this webcam or on the Jetson**. If something fails, photograph the screen, that already helps.

*More to try another day (people in the picture, a spot on the lawn): `python3 -m smart_rover --help`.*
