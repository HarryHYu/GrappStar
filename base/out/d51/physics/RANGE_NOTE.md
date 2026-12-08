D51 range and motor note (physics, base/physics/d51.py)

Dart KEDGE v35, 249.6 g. Two Century C-243 springs, 12.1 J stored. Muzzle 7.55 m/s at 34 deg with the line taut (take-up) and the 0.8 N spincast peel.

Range (m) from the ground point under the rail pivot, level ground:
pitch | 0.3 N | 0.5 N | 0.8 N | 1 N
26 | 4.95 | 4.61 | 4.15 | 3.87
28 | 5.06 | 4.70 | 4.20 | 3.90
30 | 5.16 | 4.76 | 4.23 | 3.91
32 | 5.23 | 4.81 | 4.24 | 3.91
34 | 5.29 | 4.84 | 4.24 | 3.88
36 | 5.32 | 4.84 | 4.21 | 3.84
38 | 5.33 | 4.83 | 4.17 | 3.79
40 | 5.32 | 4.79 | 4.11 | 3.72
42 | 5.28 | 4.74 | 4.04 | 3.64

Best angle per peel: 0.3 N: 5.33 m at 38 deg; 0.5 N: 4.84 m at 36 deg; 0.8 N: 4.24 m at 32 deg; 1.0 N: 3.91 m at 30 deg.
At the fixed 34 deg: 4.24 m at 0.8 N (flight 0.85 s, apex 1.23 m). The range curve is flat from 30 to 36 deg; 34 deg loses under 2 percent at 0.8 N and is the optimum if the real peel is nearer 0.5 N. About 4.5 m needs a peel near 0.3 N: measure the peel (pull the line off the full spool with the luggage scale) and refit.

Cock: 2.9 N m at the cock stop (395 deg), 3.07 N m at full draw: about 4.69 to 4.87 A (trip 6.5 A).
Reel: rotor 1.25 x wiper, line 0.106 to 0.15 m/s at free speed. A 40 N tow at the dart needs 2.76 N m (4.54 A) with a full spool, 1.95 N m empty. The shear pin (5 N m) slips at 72.4 N (full) to 102.6 N (empty) at the dart.
Tension law for the firmware: T_dart = 13.2 x (25.5 / r_pack) x (I - I_free) - 1.5 N.

Tow push on the carriage over the lip roller at 34 deg (spring preload 19.9 N): dart 1 m: 27.7 N at 50 N, 22.1 N at 40 N; dart 2 m: 17.7 N at 50 N, 14.2 N at 40 N; dart 3 m: 14.4 N at 50 N, 11.6 N at 40 N; dart 4.5 m: 12.4 N at 50 N, 9.9 N at 40 N. Keep tows at 40 N (cap 50 N) while the dart is 2 m or more out; inside 1 m the line pulls steeply down and only the light reel-in tension is allowed (the anchored tow is over by then).
