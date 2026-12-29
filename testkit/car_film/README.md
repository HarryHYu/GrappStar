# Film a toy car in sand, get numbers

For the [drive back](../drive_back/README.md) and [stuck car](../stuck_car/README.md) tries: a phone film from the side gives,
ten times a second, how fast the wheel rim goes, how fast the car really goes, and how deep it has sunk. No scale needed.

**Only tried on films drawn by a computer, never on a real car.** Some lines are wrong without saying so (table below). It only reads a film; it touches no motor.

## How to film it

1. **Paper dots, 1 cm across or bigger, not shiny:**
   - **green** on the side of the body, between the two wheels;
   - **blue** in the middle of each wheel (on the hub);
   - **pink** near the tyre of each of these wheels. Without it nobody can see that a wheel turns;
   - **two red** dots, 20 cm from middle to middle, on a flat stick.
2. **The stick** lies flat and level in the sand, right in front of the wheels, along the way the car drives. As close to the
   wheels as you can: 3 cm nearer to the phone than the wheels makes the car's speed about 4 % wrong.
3. **Phone** at the side, level, as high as the car, about 60 cm away: you see about 60 cm of ground. Rest it on something.
4. **Film** 1080p, 60 pictures a second if it can. Start, wait 1 second, then drive. About 5 to 10 seconds.
5. Nothing else green, blue, pink or red in the picture. Sun from behind you. Blow sand off the dots between tries.

With an adult; ask the owner of the ground first; never dig deeper than 5 cm; fingers away from turning wheels.

## Only a phone: `car_film.html`

Put [car_film.html](car_film.html) on the phone and open it in the browser. No internet, nothing leaves the phone.
Type the wheel's size, choose a film, look at the rings (a colour without one: press its button, tap the dot once), press
**Read the film**. It plays the film with the slip curve and the moment "stop now"; **Share** or **Copy** gives the table.
It reads after filming, not live. A slow phone reads 15 pictures a second instead of 30 and says so. It was tried in Chromium on a
computer only, not on a real phone. How close it is to the program: [LIMITS_page.md](LIMITS_page.md).

## With a computer: one command

```
pip install opencv-python-headless numpy          (once)
python car_film.py myfilm.mp4 --wheel 5           (diameter of the wheel over the tyre, in cm)
```

In `myfilm_result`:

| File | What it is |
|---|---|
| `check.jpg` | **look at it first:** is every dot named with its colour? |
| `drive.csv` | `t_s, wheel_mm_s, ground_mm_s, wheel_known, way_mm, sink_mm, turns` |
| `curve.png` | speeds and sinkage over time. Orange ticks: not sure |

Plus: to the right in the picture, a speed is above 0. Sinkage above 0 is deeper than at the start. `turns` counts only what
was seen. Where the car's speed or the sinkage is not sure, the cell is empty. Where the wheel is not sure, `wheel_known`
is 0 and `wheel_mm_s` is 0, because the alarm's program needs a number there; **that 0 is not a measurement.**

## Ask the stuck alarm

```
python ../../jetson_smart/stuck_alarm_kit/replay.py myfilm_result/drive.csv --radius 0.025 --width 0.02
```

It says when the [alarm](../../jetson_smart/stuck_alarm_kit/README.md) would have called. Where many wheel lines are not
known, it is deaf there: it starts again after each of them. Its rule was chosen for a bigger rover, not for a toy.

## How well (drawn films)

`python made_car_films.py 60 100` draws 60 films (drive, half slipping, digging in, standing, driving back) with known numbers;
every second one has more shake, a shadow, a sun spot, sand on the dots and blur. Right means: speeds within 15 mm/s or 10 %,
way within 5 mm or 3 %, sinkage within 3 mm.

29 December 2026, 60 films not used while building (`python made_car_films.py 60 200`):

| What (every 0.1 s) | right | wrong | not sure |
|---|---|---|---|
| wheel rim speed | 96.3 % | 1.8 % | 1.9 % |
| car speed | 96.9 % | 0.1 % | 3.0 % |
| way | 97.0 % | 0.0 % | 3.0 % |
| sinkage | 94.3 % | 2.7 % | 3.0 % |

The alarm's "stop now", fed from the film instead of the truth: the same in 56 of 60 films (36 quiet in both, 20 calls within
half a second), 2 calls missed, 2 at another time, none false. Most wrong sinkage lines are in two hard films, where it was
more than 3 mm off for over 3 seconds: **a few millimetres of sinkage are not safe to quote.**

A drawn car is far easier than a real one: flat colours, a wheel that stays round, a phone that does not lean, sand that does
not fly. **The first real film decides.** Then check one thing by hand: push the car 20 cm along a ruler and see if `way_mm`
says 200.

Tests: `python -m unittest test_car_film`.
