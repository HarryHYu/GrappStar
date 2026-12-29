# The ground scanner

A webcam looks at the ground in front of it. The screen shows squares lying on the ground:

| colour | it means |
|---|---|
| green | looks like soft earth or sand |
| yellow | grass |
| red | stones or hard edges |
| grey | it does not know |

The white circle is the best spot it sees, with its distance in metres. No circle: it sees no good spot.

**No circle** also when it sees a person, a cat or a dog, or when it cannot check for them (too dark, too blurred).
Other animals are not looked for here: the small model took drawn stones for birds and sheep.
This check is the project's own (`smart_rover/seeing.py`); it can miss somebody: never trust it for safety.

**It is a guess, not a measurement.** A camera sees colour and outlines. It cannot feel the ground: a soft looking
crust can be hard, and a flat stone with the colour of the earth can be missed. It was tested only on **drawn**
ground (see below), not yet on a real garden. It moves nothing: no motor, no launcher, nothing is sent anywhere.

## Where it fools itself

- **Anything flat in an earth colour is green:** terracotta tiles, cardboard, straw, mud or brown water, wood, a rug,
  skin, concrete under a warm lamp. Film it on real earth or sand.
- **Film in bright light and hold the camera still.** In a dim or blurred picture it says grey.
- It does not see holes, slopes or how deep the earth is.

## Start on the Jetson (webcam plugged in)

The files come with the usual download of the project. Then:

```bash
python3 ~/GrappStar/jetson_smart/start.py scan --check
python3 ~/GrappStar/jetson_smart/start.py scan
```

Nothing to install: the Jetson already has Python, OpenCV and numpy. Only if `--check` says `Missing`:
`sudo apt install python3-opencv python3-numpy` (never `pip install opencv-python` on the Jetson).

On a laptop: `python -m pip install opencv-python numpy`, then `python scanner.py`.

## Set it up once

1. Fix the webcam so that it cannot wobble, about half a metre above the ground, looking forward and down.
2. Measure from the lens straight down to the ground with a ruler.
3. Start the scanner. Press `h` (higher) or `H` (lower) until the number at the top is your measured height.
4. Press `t` (look more down) or `T` (less) until the thin line lies where flat ground would end (the horizon).
   With the camera looking steeply down the line is above the picture: then measure the angle with a phone
   level held against the camera and use that number.

The two settings are remembered.

## Keys

| key | does |
|---|---|
| `h` / `H` | camera height up / down |
| `t` / `T` | look more / less down |
| `f` (or `r`) | film on / off: a 1080p film with the squares, in `~/ground_scanner_films` |
| `p` | one photo, same folder |
| `w` | window / full screen |
| `q` | quit |

A red dot on the screen shows that it records. The dot is not in the film.

## Camera not found

1. Pull the webcam's USB plug out, put it into another socket (a blue one), wait 5 seconds.
2. Close every other program that uses the camera.
3. `ls /dev/video*` Nothing listed: the Jetson does not see the camera.
4. Listed but no picture: `python3 ~/GrappStar/jetson_smart/start.py scan --camera 1` (or `2`).

## Try it without a camera

```bash
cd ~/GrappStar/jetson_smart/ground_scanner
python3 scanner.py --video garden.mp4                    # a film or a photo
python3 scanner.py --video garden.mp4 --save out.mp4     # no window, writes a new film
```

For a film or photo say how it was taken: `--height 0.6 --tilt 30`.

## How good is it?

Only on **drawn** ground, never yet on a real garden. Squares counted one by one against what was really drawn there:

| test | right | wrong |
|---|---|---|
| 24 drawn gardens with grey stones, not used for setting the rules | 1916 of 2075 (92 %) | 159 |
| 10 harder ones, the stones have the colour of the earth | 443 of 471 (94 %) | 28 |

The second number hides the weak point: of the **29 earth-coloured stones squares, 9 were called soft**. Grey stones:
8 of 182 were called soft. Real ground will be harder than drawings: count on more mistakes.

Speed on a 4 core test computer: 15 to 20 pictures a second. Not measured on the Jetson (`--check` says it).

To draw the test ground and count again (needs Blender as a Python module, so not on the Jetson):

```bash
python make_test_ground.py /tmp/ground --seeds 101 102 103
python make_test_ground.py /tmp/ground --count
python -m pytest test_scanner.py
```

## A network instead of the rules

`python3 ~/GrappStar/jetson_smart/start.py scan --net my_net.py` — the file needs `classify(squares)`: a list of 32 x 32 pictures of the squares
seen from above goes in, a list of numbers comes out (0 do not know, 1 soft, 2 grass, 3 stone).

## The files

| file | what is in it |
|---|---|
| `scanner.py` | camera, keys, recording |
| `ground.py` | where the ground is in the picture (the perspective) |
| `judge.py` | colour and outline rules, the best spot |
| `draw.py` | squares, circle, words |
| `make_test_ground.py` | drawn test ground, counting |
| `test_scanner.py` | tests |
