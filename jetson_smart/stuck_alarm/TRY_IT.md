# Try the alarm with a toy car in sand

1. First the eye, 10 minutes: **[EYE_TEST.pdf](EYE_TEST.pdf)** (`python3 try_alarm.py --ruler`, push the car 1 m three times).
2. Webcam on the car, 20 cm above the sand, 45 to 60 degrees down, ahead of a wheel, a lamp beside it. Lower? `--height 0.12`.
3. `python3 try_alarm.py`, let the car roll freely and press **C**: now it knows how fast your wheels go.
4. **SPACE** when you switch the motor on. Drive into the loose sand. The motor stays yours: the program switches nothing.
5. Big letters: **OK**, **WARNING** (half of the way is lost, beep), **STOP** (still so), **BLIND** (it cannot warn: more light or grain).
6. **D** the moment the wheels dig and the car stops coming. **N** if the run went well. Then motor off.
7. Do this until 20 runs ended with D, and some good runs too, with a soft bit and a turn in them.
8. At the end (**q**): called in time n of 20, false calls a minute. Every call is in `try_alarm.csv`, run after run.
9. It warns about 1.3 s after the wheels start to spin (drawn pictures). If your car digs in faster, that is too late: write it down.
10. Battery out before a hand goes near the wheels; sand stays away from the Jetson. `--demo` shows it all without a camera. Never tried with a real webcam yet.
