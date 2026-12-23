Range, motor and strength note of the base (physics, base/physics/d51.py), state D55

Dart KEDGE v37, 254.7 g. Moving parts of the launcher 147 g, drum 41 g (all from the CAD).

| Springs | energy (J) | speed (m/s) | range (m) | flight (s) | highest point (m) | same speed by hand formula |
|---|---|---|---|---|---|---|
| 3 | 18.09 | 8.15 | 5.94 | 0.97 | 1.46 | 8.05 |
| 2 | 12.06 | 6.82 | 4.36 | 0.84 | 1.16 | 6.82 |
| 1 | 6.03 | 4.24 | 1.99 | 0.61 | 0.74 | 4.2 |

Rail at 34 deg, level ground, measured from under the main shaft. The finger on the drum pushes with 0.5 N, which is 0.42 N of drag on the line. More or less push (three springs, 34 deg):
0.25 N: 6.37 m, 2.16 m of loose line after landing; 0.5 N: 5.94 m, 1.00 m of loose line after landing; 1 N: 5.18 m, 0.35 m of loose line after landing; 1.5 N: 4.52 m, 0.14 m of loose line after landing.

Cocking 3 springs: 4.6 N m at the main shaft, 2.33 N m at the motor's white wheel (2.75 without grease): 39 percent of the guessed 6 N m, about 5.57 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (2.21 times).
Stopping the carriage, 3 springs: 5.5 J into the two TPU bumpers: 27.5 mm and 443 N if the TPU is soft, 19.6 mm and 561 N if hard (40 mm is all there is).
Cocking 2 springs: 3.07 N m at the main shaft, 1.55 N m at the motor's white wheel (1.83 without grease): 26 percent of the guessed 6 N m, about 4.21 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (3.32 times).
Stopping the carriage, 2 springs: 3.82 J into the two TPU bumpers: 23.1 mm and 331 N if the TPU is soft, 16.4 mm and 467 N if hard (40 mm is all there is).
The dart is pushed with up to 25.4 g (50.2 ms stroke). The line is taut at the shot and pulls the drum round with at most 7.7 N.

Winch: line 5.1 to 7.5 cm/s at free speed. A 50 N tow needs 0.82 N m at the white wheel (2.94 A) with a full drum. The most the drive can pull before the pins break or the motor stops: 139 N (full drum) to 202 N (empty).
Tension law for the firmware: T_dart = 15.4 x (29 / r_pack) x (I - I_free) - 1.5 N (from the motor guess: calibrate with the luggage scale).
A strong pull with the dart close and low pushes the carriage back off its place: keep it under 40 N inside 2.0 m and under 50 N inside 3.6 m (two springs).

Strength of the winch (allowed: PPA-CF 80 MPa along the layers, 30 across, gear teeth 25; PLA 40 and 15, gear teeth 15, once 40):
- 50 N tow and half as much again: drum torque 2.18 N m (line 75 N, full drum). Dogs 1.76 MPa (factor 17.0), screw 1.01 MPa (29.7), shaft 2.75 MPa (10.9), 20 teeth gear 8.5 MPa (2.9), row of 26 teeth 7.8 MPa (1.9), 30 teeth ring 7.5 MPa (2.0), post of a gear of the row 2.12 MPa (7.1).
- the pins break: drum torque 6.78 N m (line 234 N, full drum). Dogs 5.47 MPa (factor 5.5), screw 3.13 MPa (9.6), shaft 8.58 MPa (3.5), 20 teeth gear 26.5 MPa (2.3), row of 26 teeth 24.2 MPa (1.7), 30 teeth ring 23.3 MPa (1.7), post of a gear of the row 6.61 MPa (2.3).
- Launch sleeve's hex cup when the pins break: 5.2 MPa. Winch frame: its two screws pull with 79 N each at the tow, 248 N when the pins break (an M3 insert holds about 600 N or more in PLA); its walls 4.4 MPa.
