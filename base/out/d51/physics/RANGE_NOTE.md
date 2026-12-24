Range, motor and strength note of the base (physics, base/physics/d51.py), state D55

Dart KEDGE v37, 254.7 g. Moving parts of the launcher 152 g, drum 41 g (all from the CAD).

| Springs | energy (J) | speed (m/s) | range (m) | flight (s) | highest point (m) | same speed by hand formula |
|---|---|---|---|---|---|---|
| 3 | 14.78 | 7.24 | 4.79 | 0.88 | 1.25 | 7.17 |
| 2 | 9.85 | 6.03 | 3.50 | 0.77 | 1.01 | 6.05 |
| 1 | 4.93 | 3.82 | 1.68 | 0.57 | 0.69 | 3.8 |

Rail at 34 deg, level ground, measured from under the main shaft. The finger on the drum pushes with 0.5 N, which is 0.46 N of drag on the line. More or less push (three springs, 34 deg):
0.25 N: 5.17 m, 1.79 m of loose line after landing; 0.5 N: 4.79 m, 0.81 m of loose line after landing; 1 N: 4.12 m, 0.27 m of loose line after landing; 1.5 N: 3.55 m, 0.10 m of loose line after landing.

Cocking 3 springs: 3.92 N m at the main shaft, 1.98 N m at the motor's white wheel (2.34 without grease): 33 percent of the guessed 6 N m, about 4.97 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (2.59 times).
Stopping the carriage, 3 springs: 4.37 J into the two TPU bumpers: 30.5 mm and 333 N if the TPU is soft, 22.0 mm and 397 N if hard (40 mm is all there is).
Cocking 2 springs: 2.61 N m at the main shaft, 1.32 N m at the motor's white wheel (1.56 without grease): 22 percent of the guessed 6 N m, about 3.81 A (trip 8 A). The filament pins break at 10.16 N m at the main shaft (3.89 times).
Stopping the carriage, 2 springs: 3.03 J into the two TPU bumpers: 25.9 mm and 249 N if the TPU is soft, 18.3 mm and 330 N if hard (40 mm is all there is).
The dart is pushed with up to 21.1 g (55.4 ms stroke). The line is taut at the shot and pulls the drum round with at most 7.1 N.

Winch: line 5.1 to 6.9 cm/s at free speed. A 50 N tow needs 1.72 N m at the white wheel (4.51 A) with a full drum. The most the drive can pull before the pins break or the motor stops: 149 N (full drum) to 202 N (empty).
Tension law for the firmware: T_dart = 16.6 x (27 / r_pack) x (I - I_free) - 1.5 N (from the motor guess: calibrate with the luggage scale).
A strong pull with the dart close and low pushes the carriage back off its place: keep it under 40 N inside 1.9 m and under 50 N inside 3.5 m (three springs). With two springs: under 30 N inside 2.6 m and under 35 N inside 4.2 m.

Strength of the winch (allowed: PPA-CF 80 MPa along the layers, 30 across, gear teeth 25; PLA 40 and 15, gear teeth 15, once 40):
- 50 N tow and half as much again: drum torque 2.02 N m (line 75 N, full drum). Dogs 1.64 MPa (factor 18.3), screw 0.94 MPa (31.9), shaft 2.56 MPa (11.7), its thinner six sided end 2.15 MPa (7.0), 20 teeth gear 7.9 MPa (3.2), row of 26 teeth 7.2 MPa (2.1), 30 teeth ring 7.0 MPa (2.2), post of a gear of the row 1.98 MPa (7.6).
- the pins break: drum torque 6.78 N m (line 251 N, full drum). Dogs 5.47 MPa (factor 5.5), screw 3.13 MPa (9.6), shaft 8.58 MPa (3.5), its thinner six sided end 7.18 MPa (2.1), 20 teeth gear 26.5 MPa (2.3), row of 26 teeth 24.2 MPa (1.7), 30 teeth ring 23.3 MPa (1.7), post of a gear of the row 6.61 MPa (2.3).
- Launch sleeve's hex cup when the pins break: 5.2 MPa. Winch frame: its two screws pull with 74 N each at the tow, 247 N when the pins break (an M3 insert holds about 600 N or more in PLA); its walls 4.4 MPa.
