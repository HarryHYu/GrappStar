# The black box: what the camera is really good for

24 December 2026. As a warning before digging in, the webcam alone failed: in time in 0 of 8 real cases. **So don't ask it to warn. Let it remember.** The box always keeps the last 30 seconds. When something goes wrong it writes them down, plus the next 5. Then you can see afterwards why the rover got stuck.

```bash
python3 ~/GrappStar/jetson_smart/start.py box
```

**SPACE saves, q ends.** The films lie in the folder `smart_rover_box` in your home folder, each with a small table of times. Got stuck? You have about 25 seconds to press.

On the rover, without a monitor (over ssh): **ENTER saves, Ctrl+C ends.**

```bash
python3 ~/GrappStar/jetson_smart/start.py box --no-screen
```

## It can also save by itself

When a rover digs in, its driver nearly always does the same thing: **they drive back.** The box can watch for that. Then your driving program must write the ordered speed into a small file, at least twice a second, also when nothing changes:

```python
open("/tmp/orders.txt", "w").write(str(speed))    # 0.2 forward, 0 stop, -0.2 back
```

```bash
python3 ~/GrappStar/jetson_smart/start.py box --orders /tmp/orders.txt
```

No number for 2 seconds: the screen says that it can't save by itself. The key still works.

## How good is it? Counted on real drives

A robot of 1.6 m in forest and snow ([FoMo](https://registry.opendata.aws/fomo-norlab/), Norlab, Université Laval, CC BY 4.0), 636 minutes, really stuck 18 times. The rule was not fitted to them, but I had seen some of these drives before.

| It saves by itself when | The whole dig-in is in the film | Films | A real loss in the film (half of the way) | Nothing special in it |
|---|---|---|---|---|
| **it is told to go forward, then back within 3 s** (built in) | **17 of 18** | 131 | **100** | 31 |
| it is told to drive, but stands still for 3 s | **0 of 18** | 12 | 0 | 12 |

- **The second rule was my task and sounds right, but it finds nothing.** Real drivers go back after about 1 second, they don't wait for 3.
- The one it missed: the driver never went back.
- The films cover 49 of the 636 minutes. So by luck it would have about 1 or 2 of the 18.
- **With the real pictures:** 11 dig-ins, about 5 pictures a second. In 8 the box wrote the film by itself. In 3 the pictures end before the driver went back.
- **A trial on this computer, not on the Jetson:** 60 s of real robot video, 1280 x 720. One film of 35 seconds, 12 MB, no picture missing. The program took under 200 MB of memory.

**Honest:** a big robot with a person at the stick, not our rover. A driver who often turns round gets more films for nothing. **If the power fails, the last 30 seconds are gone,** they are only in the memory. A film with people in it: ask them, or delete it.

## Why not the two other ideas?

- **How deep does the wheel stand, from a picture?** I can't say how good that would be: none of our real recordings shows a wheel from the side with a known depth. A ruler beside the wheel is better.
- **Is there 3 m of free sand for a throw?** A person must always mean NO, and there the program fails: on real photos it missed 16 of 62 small far people (`SMART_ROVER.md`). So it may never say "free". Your eyes do that.

## Do it again

`tools/box_trial.py FOLDER`, with the folder from `tools/fetch_slip.py`. Numbers in `results/box.json`.
