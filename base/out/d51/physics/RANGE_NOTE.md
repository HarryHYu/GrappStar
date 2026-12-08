D51 range and motor note (physics, base/physics/d51.py)

Dart KEDGE v35, 249.6 g. Two Century C-243 springs, 12.1 J stored. Muzzle 7.56 m/s at 34 deg with the line taut (take-up) and the 0.8 N spincast peel.

Range (m) from the ground point under the rail pivot, level ground:
pitch | 0.3 N | 0.5 N | 0.8 N | 1 N
26 | 4.97 | 4.65 | 4.21 | 3.94
28 | 5.09 | 4.74 | 4.26 | 3.97
30 | 5.19 | 4.81 | 4.30 | 3.99
32 | 5.27 | 4.86 | 4.31 | 3.98
34 | 5.32 | 4.89 | 4.31 | 3.96
36 | 5.36 | 4.90 | 4.29 | 3.93
38 | 5.37 | 4.88 | 4.25 | 3.88
40 | 5.36 | 4.85 | 4.19 | 3.81
42 | 5.32 | 4.80 | 4.12 | 3.73

Best angle per peel: 0.3 N: 5.37 m at 38 deg; 0.5 N: 4.90 m at 36 deg; 0.8 N: 4.31 m at 32 deg; 1.0 N: 3.99 m at 30 deg.
At the fixed 34 deg: 4.31 m at 0.8 N (flight 0.86 s, apex 1.24 m). The range curve is flat from 30 to 36 deg; 34 deg loses under 2 percent at 0.8 N and is the optimum if the real peel is nearer 0.5 N. About 4.5 m needs a peel near 0.3 N: measure the peel (pull the line off the full spool with the luggage scale) and refit.

Cock: 2.9 N m at the cock stop (395 deg), 3.07 N m at full draw: about 4.69 to 4.87 A (trip 6.5 A).
Reel: rotor 1.25 x wiper, line 0.106 to 0.15 m/s at free speed. A 40 N tow at the dart needs 3.11 N m (4.93 A) with a full spool, 2.2 N m empty. The shear pin (5 N m) slips at 64.2 N (full) to 91.0 N (empty) at the dart.
Tension law for the firmware: T_dart = 11.7 x (25.5 / r_pack) x (I - I_free) - 1.5 N.

Tow push on the carriage over the lip roller at 34 deg (spring preload 19.9 N): dart 0.5 m: 43.5 N at 50 N, 34.8 N at 40 N, the carriage stays on its stop up to 22.9 N; dart 1 m: 27.7 N at 50 N, 22.1 N at 40 N, the carriage stays on its stop up to 36.0 N; dart 1.5 m: 21.1 N at 50 N, 16.9 N at 40 N, the carriage stays on its stop up to 47.2 N; dart 2 m: 17.7 N at 50 N, 14.2 N at 40 N, the carriage stays on its stop up to 56.2 N; dart 3 m: 14.4 N at 50 N, 11.6 N at 40 N, the carriage stays on its stop up to 68.9 N; dart 4.5 m: 12.4 N at 50 N, 9.9 N at 40 N, the carriage stays on its stop up to 80.5 N. The in-line reel puts no load on the carriage between the eye and the pusher hole; only the line's turn over the lip roller at the carriage front pushes it, which is the fixed rail and the dart on the ground, not the reel. Cap the tow by line out: the stop-holding tension (with a 0.8 margin) falls below 40 N inside 1.6 m and below 50 N inside 2.4 m of dart distance.

Short cock: 20 mm slack goes taut at 2.71 m/s, momentum flux 0.004 N, loop impulse 3.3e-05 N s; 36 mm slack goes taut at 3.59 m/s, momentum flux 0.008 N, loop impulse 7.8e-05 N s; 45 mm slack goes taut at 3.99 m/s, momentum flux 0.01 N, loop impulse 0.000108 N s. The spool does not turn, so the line only starts to peel (0.8 N): no snatch on the line or the dart and no range change. The loop hangs up to about 30 mm under the line between the eye and the cocked yoke, over the rail block, and pulls straight in the first 20 to 45 mm of the shot.
