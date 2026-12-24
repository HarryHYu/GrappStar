# First result in 5 minutes

**Never used the Jetson before? Take the printed page [JETSON_FIRST.pdf](../docs/build/JETSON_FIRST.pdf):** it says how to open the Terminal and what to do with every message.

Only the Jetson, its monitor and the webcam. Type each box, then press Enter. It works from any folder and needs no internet after box 1.

**1. Get the newest version.** One line at a time. The first time you need the internet for this, later you can skip it.

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
cd ~/GrappStar
ls jetson_smart/start.py
```

Good: the word `DONE`, and at the end `jetson_smart/start.py`. Something else? The table on `docs/build/JETSON_FIRST.pdf` says what to do.

**2. What can this machine do?** Plug the webcam in first.

```bash
python3 ~/GrappStar/jetson_smart/start.py check
```

Ten lines appear. `ok` is good, `?` means so so or not known, `NO` comes with the thing to do. The last line should say **READY**.

**3. Put it up.** A cloth with a pattern flat on the table. Webcam on a book, lens 20 cm above the cloth, looking forward and a little down. Light on.

**4. Start**

```bash
python3 ~/GrappStar/jetson_smart/start.py demo
```

**5. Your first result**

| You | The screen |
|---|---|
| leave the camera still | **STUCK**, after about 2 s |
| push the book forward, a hand's width each second | **MOVING** |
| stop | first **DIGGING IN** (orange), then **STUCK**, after 2 to 4 s |
| cover the lens | **CANNOT TELL**. Always, with the lens free? More light, clean lens, a cloth with a pattern |

To end it: click into the picture, then press `q`. Ctrl+C in the Terminal works too.

**6. And the motors?** The same show, with what the program would tell them (pretended). Push the camera, then shake it on the spot: it says **MOTORS OFF**. Then pull the camera slowly back.

```bash
python3 ~/GrappStar/jetson_smart/start.py rescue
```

**7. Is the ground firm enough?** A sheet of paper with a pattern (newspaper) and two lines 15 cm apart. It counts down. At `In 0 s` begin to push the camera from line to line, in 4 s: **FIRM**. Begin a second late and it says **SET ANCHOR**: wait, it starts again by itself. Next time push it only half as far: **SET ANCHOR**.

```bash
python3 ~/GrappStar/jetson_smart/start.py probe
```

**8. A person with one button.** When would *you* set a screw? The test with a film of the garden is in `PRESS_TEST.md`.

```bash
python3 ~/GrappStar/jetson_smart/start.py watch
```

**If something is wrong,** the program says so in one sentence and what to do. Special cases:

The webcam has another number (try 0, 1, 2):

```bash
python3 ~/GrappStar/jetson_smart/start.py demo --camera 1
```

The lens is not 20 cm up (here 12 cm). Don't point it steeper than 20 degrees down when it is that low: it sees too little ground and is blind half of the time.

```bash
python3 ~/GrappStar/jetson_smart/start.py demo --height 0.12
```

It says "Something went wrong that I did not expect":

```bash
cat ~/smart_rover_problem.txt
```

Send that text.

**What it means.** The program pretends that the rover's wheels turn, and the camera checks whether the picture really moves. More to try and a plan for a film: `DESK_PLAN.md`. How good it is: `SMART_ROVER.md`, section 2.
