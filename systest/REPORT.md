# System test report (22 Dec 2026)

What it is: a whole GrappStar mission on a PC, without any hardware. The three programs are the real ones and talk over their
real kind of link; only the machines around them are models. Older reports (D50 base, dart v34) are in git history.

| Part | What runs | Link |
|---|---|---|
| Base | the firmware logic that is compiled into the board (`firmware/base/grappstar_base/base_logic.h`, base-3.0.0) with a model of motor, springs, line and contacts (`firmware/base/test/sim.h`) | a serial line, like the USB cable |
| Dart | the unchanged dart firmware (`firmware/dart/kedge_dart`, v4.5) with a model of its motors, battery and motion sensor | HTTP, like over WiFi |
| Jetson | the real mission program (`jetson/grappstar`), the camera pictures and the flight video are drawn by the computer | |

`harness.py` plays the outside world: the flight, the ground, the rover that drives toward the dart, a person who answers
every question of the operator page, and the faults. After each run it compares what the programs say with what the models really
did (for example the pull on the line, the state of the launcher, whether anything was shot by accident).

## Run it

```bash
cd grappstar
sh systest/batch.sh 2                                  # everything, two at a time, about 45 minutes
python3 systest/harness.py --scenario nominal          # one scenario
python3 systest/harness.py --list                      # their names
sh systest/stop_all.sh                                 # stop a running batch
```

It needs a C++ compiler, Python with numpy, opencv and pyserial. Results: `systest/runs/<scenario>/` (`summary.json`, `timeline.jsonl`,
the logs of the three programs).

## Results

@RESULT@

| Scenario | What happens | Result |
|---|---|---|
@TABLE@

## What it found in this round

- After a tow the mission sends stop and the next tow in one moment. The base then said "holding at 40 N" from the memory of the
  last pull, without turning the motor, although the rover had driven closer and the line was loose. Fixed in the firmware.
- The line length that the Jetson tells the base after a landing left out the metre of line that the drum gives off after the
  landing. A tow was limited more than needed, and a retrieve could stop with "no SW_SEATED" before the dart was home. Fixed.
- A shot that lands much shorter than the physics says was estimated about 28 percent too short a second time. Fixed.
- With a very short, stiff line a check pull of 15 N peaked near 40 N, because the line went tight at full speed. The loose line now
  comes in slower toward a low limit and near the base.

## What it does not show

The models are not the machine. The motor, the friction, the springs, the stiffness of the line and the ground are guesses, and the line
in the model has no knots and does not snag by itself. Radio range, electrical noise, broken wires inside a board and real video are
not in it. On a very short, stiff line (under about 3 m) the real pull can be up to 18 N more than the limit.
