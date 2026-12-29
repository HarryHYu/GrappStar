# Try the ground scanner (10 minutes, in daylight)

1. Plug the webcam into the Jetson. Hold it still, about half a metre high, looking forward and down.
2. Type: `python3 ~/GrappStar/jetson_smart/start.py scan`
3. Press `h`/`H` until the number is the camera's height, `t`/`T` until it says the angle you have.
4. Point it at these five, one after the other: **bare earth, grass, stones, sand or gravel, a hard floor.**
5. At each one press `f` (film on), count to ten, press `f` again. `p` takes a photo, `q` quits.
6. Bare earth all grey or red? Quit, start again with `--rules` at the end of the command and film that one too.

**Send back:** the films from the folder `ground_scanner_films`, and for each of the five one line:
what it was, and what colour was wrong. A stone shown green matters most.

It is a computer guess, not a measurement. It moves nothing.
