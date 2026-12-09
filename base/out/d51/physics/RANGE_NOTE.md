D51 range and motor note (physics, base/physics/d51.py)

Dart KEDGE v35, 249.6 g. 3 Century C-243 springs, 18.1 J stored. Muzzle 9.41 m/s at 34 deg with the line taut (take-up) and the 0.8 N spincast peel.

Range (m) from the ground point under the rail pivot, level ground:
pitch | 0.3 N | 0.5 N | 0.8 N | 1 N
26 | 7.18 | 6.74 | 6.13 | 5.76
28 | 7.39 | 6.90 | 6.24 | 5.84
30 | 7.56 | 7.04 | 6.32 | 5.89
32 | 7.71 | 7.14 | 6.37 | 5.91
34 | 7.81 | 7.20 | 6.38 | 5.90
36 | 7.89 | 7.24 | 6.37 | 5.86
38 | 7.92 | 7.24 | 6.33 | 5.80
40 | 7.93 | 7.21 | 6.27 | 5.72
42 | 7.90 | 7.15 | 6.17 | 5.61

Best angle per peel: 0.3 N: 7.93 m at 40 deg; 0.5 N: 7.24 m at 38 deg; 0.8 N: 6.38 m at 34 deg; 1.0 N: 5.91 m at 32 deg.
At the fixed 34 deg: 6.38 m at 0.8 N (flight 1.02 s, apex 1.66 m). The range curve is flat near the best angle: 34 deg is within 1 percent of the best angle for every peel from 0.3 to 1 N. Measure the peel (pull the line off the full spool with the luggage scale) and refit.

Cock: 4.36 N m at the cock stop (395 deg), 4.6 N m at full draw: about 6.29 to 6.56 A (trip 8 A). The coupler shear pin slips at 7 N m (1.52 x the full-draw torque, 9.2 A); the wiper stalls near 15 N m.
Springs: 3 x Century C-243, 18.1 J. The dart accelerates at up to 34.9 g on the carriage (43.7 ms stroke, 120.3 N at full draw). Carriage stop: 3.9 J kinetic (88 g) + 0.61 J spring pull over the travel = 4.5 J of the 5.48 J the stop units take (82 percent; peak 396.7 N, leaves 37.7 MPa).
Reel: rotor 1.25 x wiper, line 0.082 to 0.124 m/s at free speed. A 40 N tow at the dart needs 2.55 N m (4.31 A) with a full spool, 1.7 N m empty. The shear pin (7 N m) slips at 109.8 N (full) to 164.6 N (empty) at the dart.
Tension law for the firmware: T_dart = 14.3 x (21 / r_pack) x (I - I_free) - 1.5 N.

Tow push on the carriage over the lip roller at 34 deg (spring preload 29.9 N): dart 0.5 m: 43.5 N at 50 N, 34.8 N at 40 N, the carriage stays on its stop up to 34.4 N; dart 1 m: 27.7 N at 50 N, 22.1 N at 40 N, the carriage stays on its stop up to 54.0 N; dart 1.5 m: 21.1 N at 50 N, 16.9 N at 40 N, the carriage stays on its stop up to 71.0 N; dart 2 m: 17.7 N at 50 N, 14.2 N at 40 N, the carriage stays on its stop up to 84.4 N; dart 3 m: 14.4 N at 50 N, 11.6 N at 40 N, the carriage stays on its stop up to 103.5 N; dart 4.5 m: 12.4 N at 50 N, 9.9 N at 40 N, the carriage stays on its stop up to 121.0 N. The in-line reel puts no load on the carriage between the eye and the pusher hole; only the line's turn over the lip roller at the carriage front pushes it, which is the fixed rail and the dart on the ground, not the reel. Cap the tow by line out: the stop-holding tension (with a 0.8 margin) falls below 40 N inside 0.9 m and below 50 N inside 1.2 m of dart distance.

Short cock: 20 mm slack goes taut at 3.38 m/s, momentum flux 0.007 N, loop impulse 4.1e-05 N s; 36 mm slack goes taut at 4.47 m/s, momentum flux 0.012 N, loop impulse 9.7e-05 N s; 45 mm slack goes taut at 4.96 m/s, momentum flux 0.015 N, loop impulse 0.000134 N s. The spool does not turn, so the line only starts to peel (0.8 N): no snatch on the line or the dart and no range change. The loop hangs up to about 30 mm under the line between the eye and the cocked yoke, over the rail block, and pulls straight in the first 20 to 45 mm of the shot.
