# The rover's thinking part

- **What lies here:** programs for the rover's computer with a webcam: does it move, is it digging in?
- **New:** [stuck_alarm](stuck_alarm/README.md) says ok, warning or stop when the rover seems to dig itself in. Tried in simulation and on recordings of another robot, never on ours.
- **New:** [stuck_alarm_kit](stuck_alarm_kit/README.md): the same alarm for anybody's rover, one Python file or one Arduino file, two numbers in. Threshold chosen on real records of another robot (12 of 18 dig-ins called in time); never on a rover of ours.
- **Also new:** [ground_scanner](ground_scanner/README.md) lays green, yellow and red squares on the ground in the webcam picture. A guess from colour and outlines. Ten minute try: [TRY_IT.md](ground_scanner/TRY_IT.md).
- **Is everything really running?** `python3 ~/GrappStar/jetson_smart/start.py health`: per eye and judge GREEN (the real one), YELLOW (a weaker one, and why) or GREY (not plugged in).
- **What is old:** nothing, all of December 2026.
- **Where to begin:** never typed a command? [TONIGHT.md](TONIGHT.md): eight steps to copy, 20 minutes. Else [HOW_TO.md](HOW_TO.md), five minutes, with a Jetson and a webcam. Without them read [REAL_SLIP.md](REAL_SLIP.md).
- **The ground scanner** (squares on the live picture, film it): [ground_scanner/TRY_IT.md](ground_scanner/TRY_IT.md), with three things to try indoors tonight.

**First, about the warning "digging in": don't rely on it.** On real recordings of a big robot that really got stuck, with real pictures, it came in time in **1 of 8** cases. With the true speed in place of the camera: 10 of 18. On dig-ins that we made up ourselves it looked much better: slow ones (4 to 8 seconds) were warned at least 2 seconds ahead in 58 of 66 runs. Fast ones (1 to 2 seconds) in none of 71. **Believe the real ones.** Everything about it: [REAL_SLIP.md](REAL_SLIP.md).

It looks, counts and suggests. It can't throw, pull or drive, and it never ran on our rover.

| You want to | Read |
|---|---|
| see something in 5 minutes, with a webcam on the table | [HOW_TO.md](HOW_TO.md) |
| measure something: how well does the webcam see? 40 minutes | [EYE_TEST.pdf](../docs/build/EYE_TEST.pdf) |
| **the first evening from start to end**, with a Claude on the Jetson beside you | [the page for that Claude](../jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md) |
| everything the webcam evening gave, on one screen for one photo | `python3 ~/GrappStar/jetson_smart/start.py result` |
| show slip live, with a broomstick and a string, for a film | [SLIP_EVENING.pdf](../docs/build/SLIP_EVENING.pdf) |
| **keep a film of the moment when it got stuck** (this works on real recordings) | [BLACK_BOX.md](BLACK_BOX.md) |
| know what it can and can't do | [SMART_ROVER.md](SMART_ROVER.md) |
| know how long the wheels may spin before you go back | [HOW_LONG_SPIN.pdf](HOW_LONG_SPIN.pdf) |
| know how good the warning is | [REAL_SLIP.md](REAL_SLIP.md), then [WEBCAM_ALONE.md](WEBCAM_ALONE.md) |
| count wheel turns without buying anything | [WHEEL_COUNT.pdf](WHEEL_COUNT.pdf) |
| choose a wheel for sand | [WHICH_WHEEL.md](WHICH_WHEEL.md), [WHEEL_CHECK.pdf](WHEEL_CHECK.pdf), [BIG_WHEEL.md](BIG_WHEEL.md) |
| measure how fast a wheel digs in | [DIG_IN.pdf](DIG_IN.pdf), [FILM_IT.md](FILM_IT.md) |
| know when to set a screw, and who fetches it | [WHEN_TO_SET.md](WHEN_TO_SET.md), [SCREWS.md](SCREWS.md), [PRESS_TEST.md](PRESS_TEST.md) |

```bash
python3 ~/GrappStar/jetson_smart/start.py
```
