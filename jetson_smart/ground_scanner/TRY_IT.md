# Try the ground scanner (10 minutes, in daylight)

1. Plug the webcam into the Jetson. Hold it still, about half a metre high, looking forward and down.
2. Type: `python3 ~/GrappStar/jetson_smart/start.py scan`
3. Press `h`/`H` until the number is the camera's height, `t`/`T` until it says the angle you have.
4. Point it at these five, one after the other: **bare earth, grass, stones, sand or gravel, a hard floor.**
5. At each one press `f` (film on), count to ten, press `f` again. `q` quits. Then once more with `--fine` at the end of the command.
6. Also: the same sand **dry and wet**, and a wet floor. Move the camera slowly a hand to the side while filming.

**Send back:** the films from `ground_scanner_films`, and for each ground one line: what it was, dry or wet, sun or
shade, and what colour was wrong. A stone shown green matters most.

It is a computer guess, not a measurement. It moves nothing.

## Tonight in your room, without any sand

Camera half a metre up, looking down at the floor. **What it should show was only tried on drawn pictures.** Film it anyway.

| lay down | start with | what the screen should show |
|---|---|---|
| a towel, brown or beige, spread flat; then put 3 dark things on it (a shoe, a book) | `... start.py scan --rules` | green squares and a circle; red where the things lie, the circle keeps away. It is fooled: a towel is not soil |
| a doormat | first without, then with `--rules` | without: mostly grey, no circle. With `--rules`: green, some red at rough places |
| a tray or baking sheet with salt | `... start.py scan` | grey, maybe some red at the rim, no circle: it does not know salt. A stone in the salt may turn red |

`...` means `python3 ~/GrappStar/jetson_smart/`. A blue or white cloth stays grey, a green one turns yellow ("grass").
