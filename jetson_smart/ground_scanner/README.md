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

**Real photos** (squares cut from free photos of the COCO collection, one kind of ground each, sorted by its labels).
The numbers of the judge were set on other photos than these:

| 242 test squares | right | wrong | do not know | stone or hard floor called **soft** |
|---|---|---|---|---|
| the colour and outline rules (`--rules`) | 125 | 50 | 67 | 9 of 119 |
| the small learned judge (start setting) | 133 | 22 | 87 | **3 of 119** |

**What this means for you:**
- It is careful: a stone is rarely shown green. Grass is found well (59 of 72), stones and hard floor mostly.
- **It rarely says soft: only 5 of 51 real earth or sand squares.** On bare earth expect much grey, and often no circle.
  12 of those 51 were even red. Smooth wet sand looks like a hard floor to it.
- These are squares from other people's photos, not from your webcam. Your five films will tell more.

**A second judge (`--fine`)**, taught also on German off-road photos, counted on a set that taught neither judge
(GOOSE-Ex: dark wet building-site earth, an excavator's and a robot's cameras):

| squares, GOOSE-Ex | start judge | `--fine` |
|---|---|---|
| earth called soft (of 200) | 0 | 0 |
| earth called red (of 200) | 84 | 34 |
| grass called grass (of 88) | 0 | 64 |
| stone or hard floor called soft (of 143) | 0 | 1 |

It is **not** better at finding soft ground, and it is slower (11 pictures a second on the test computer, against 19;
on the Jetson probably too slow). So it is not the start setting.

**Dry sand, wet sand, a floor:** from one picture the judges cannot tell wet sand from a floor. Two pictures a hand
apart might (the shine moves on wet ground): not built, there was nothing to test it with.

**Drawn ground** (rules only, `--rules`): 1916 of 2075 squares right on 24 drawn gardens, but 9 of 29 earth-coloured
stone squares were called soft. The learned judge does badly on drawings (it was taught photos).

Speed on a 4 core test computer: about 15 pictures a second (rules 20). Not measured on the Jetson (`--check` says it).

To draw the test ground and count again (needs Blender as a Python module, so not on the Jetson):

```bash
python make_test_ground.py /tmp/ground --seeds 101 102 103
python make_test_ground.py /tmp/ground --count
python -m pytest test_scanner.py
```

## Another judge

`python3 ~/GrappStar/jetson_smart/start.py scan --rules` uses the colour and outline rules instead of the learned judge.
`... start.py scan --net my_net.py` takes another judge: the file needs `classify(squares)`: a list of 32 x 32 pictures of the squares
seen from above goes in, a list of numbers comes out (0 do not know, 1 soft, 2 grass, 3 stone).

## The files

| file | what is in it |
|---|---|
| `scanner.py` | camera, keys, recording |
| `ground.py` | where the ground is in the picture (the perspective) |
| `tiny_net.py`, `tiny_forest.npz`, `forest.py` | the small learned judge (a forest of decision trees; OpenCV 4 or 5) |
| `train_tiny.py`, `real_test.py` | teaching it and counting on real photos |
| `make_demo.py` | makes a ten second demo film from test photos (the film is not in here: its photographers are not named yet) |
| `ground_net.py`, `ground_net.npz`, `ground_features.onnx`, `make_feature_model.py`, `train_ground.py` | the second judge (`--fine`) |
| `squares.py`, `count_ground.py`, `fetch_sets.sh`, `SOURCES.md` | the labelled photo sets and the counting |
| `judge.py` | colour and outline rules, the best spot |
| `draw.py` | squares, circle, words |
| `make_test_ground.py` | drawn test ground, counting |
| `test_scanner.py` | tests |
