# Try the alarm with a toy car in sand

1. `python3 try_alarm.py --demo` shows what you will see, without a camera. Needs numpy and OpenCV, no internet.
2. Fix the webcam on the car, 20 cm above the sand, looking down ahead of a wheel. Lower? Say it: `--height 0.12`.
3. `python3 try_alarm.py`, let the car roll freely and press **C**: now it knows how fast your wheels go.
4. **SPACE** when you switch the motor on. Drive into the loose sand. The motor stays yours: the program switches nothing.
5. It says **DRIVING**, or **HALF LOST: STOP** with a beep, or **CAMERA BLIND** (then it cannot warn: more light, more texture).
6. **D** the moment the wheels dig and the car stops coming. **N** if the run went well. Then motor off.
7. Do this until 20 runs ended with D, and do some good runs too, with a soft bit and a turn in them.
8. At the end (**q**) you read: called in time n of 20, false calls a minute. All calls are in `try_alarm.csv`, run after run.
9. Its call comes about 1.3 s after the wheels start to spin (demo). If your car digs in faster than that, it is too late: write that down.
10. Battery out before a hand goes near the wheels; sand stays away from the Jetson. Not yet tried with any real webcam.
