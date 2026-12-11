D51 range and motor note (physics, base/physics/d51.py), D52 winch drum

Dart KEDGE v35, 249.6 g. 3 Century C-243 springs, 18.1 J stored. Muzzle 9.17 m/s at 34 deg: the line is taut through the pusher hole (the two-stage fire) and the free drum spins up with the dart.

Drum spin-up in the 44.9 ms stroke: drum and dog ring 13.9 kg mm2 plus the line on it 4.5 kg mm2, at r 29: 24.2 g on the line. Peak line tension 8.3 N at the start of the stroke (32.7 g), then falling; the drum reaches 3020 rpm and holds 0.92 J (5.1 percent of the springs). What limits it: the drum's and the line's inertia (the flanges r 31.5 are most of it), times the dart's acceleration.

Range (m) from the ground point under the rail pivot, level ground, by the drag pad preload:
pitch | pad 0.5 N | pad 1 N | pad 1.5 N | pad 2 N
26 | 7.09 | 6.71 | 6.35 | 6.01
30 | 7.52 | 7.06 | 6.63 | 6.23
34 | 7.83 | 7.29 | 6.79 | 6.34
38 | 8.02 | 7.41 | 6.85 | 6.33
42 | 8.08 | 7.40 | 6.78 | 6.23
Overrun after landing (m of line the drum throws before the pad stops it): pad 0.5 N: 2.31; pad 1 N: 1.03; pad 1.5 N: 0.57; pad 2 N: 0.35.

At the fixed 34 deg with the 1.5 N pad (0.49 N of line drag at the full drum): 6.80 m (flight 1.04 s, apex 1.67 m), line tension in flight at most 0.69 N, the drum up to 3023 rpm, slack in flight at most 0 mm; after landing the drum throws 0.57 m of line in 0.22 s before the pad stops it (it lies loose in front of the rail; a stiffer pad shortens it and the range).

No slack at the shot: the fire stops on the plateau (428.5), takes up the 7.8 mm at full draw, then turns through the play to the release, so the line is taut at the pad tension. Without stage 2 the slack would run out at 2.08 m/s and snatch the free drum at about 29 N instead of the 8.3 N taut spin-up.

Cock: 4.49 N m at the cock stop (411 deg), 4.6 N m at full draw: about 6.43 to 6.56 A (trip 8 A). The coupler shear pin slips at 7 N m (1.52 x the full-draw torque).
Springs: 3 x Century C-243. The dart accelerates at up to 32.7 g (44.9 ms stroke). Carriage stop: 4.31 J of the 5.48 J the stop units take (79 percent).
Reel: drum 1.875 x wiper, line 0.177 to 0.256 m/s at free speed. A 50 N tow at the dart needs 0.87 N m (2.46 A) with a full drum, 0.6 N m empty. The shear pin slips at 114.0 N (full) to 165.4 N (empty) at the dart.
Tension law for the firmware: T_dart = 14.8 x (29 / r_pack) x (I - I_free) - 1.5 N.

Strength (PPA-CF allowables 80 MPa in the layers, 30 across, gears 25; the lower of the two cases rules):
- 50 N tow + 50 percent: drum torque 2.18 N m (line 75 N full drum). Dogs (3 of 6 loaded) 37.6 N each, bending 1.76 MPa, contact 1.67 MPa, SF 17.0. Screw: 186 N axial, flanks 1.08 MPa, SF 27.8. Shaft d18: 3.86 MPa, SF 7.8. Gears (Lewis): 16T 11.9 MPa SF 2.1, 76T 8.1 MPa, 30T 14.0 MPa SF 1.8. Idler pin 3.74 MPa, SF 21.4.
- shear pin slip: drum torque 3.73 N m (line 129 N full drum). Dogs (3 of 6 loaded) 64.5 N each, bending 3.02 MPa, contact 2.87 MPa, SF 9.9. Screw: 319 N axial, flanks 1.86 MPa, SF 16.1. Shaft d18: 6.63 MPa, SF 4.5. Gears (Lewis): 16T 20.4 MPa SF 1.2, 76T 13.9 MPa, 30T 24.0 MPa SF 1.0. Idler pin 6.42 MPa, SF 12.5.
- Finger leaves: collar 12.0 MPa, pad 20.7 MPa (PPA-CF in the layers). Sleeve hex lost motion: 3.6 MPa at the pin slip. Frame gear cheek: 4.0 MPa (PLA across layers 15).

Tow push on the carriage over the lip roller at 34 deg (spring preload 29.9 N): dart 0.5 m: 43.5 N at 50 N; dart 1 m: 27.7 N at 50 N; dart 1.5 m: 21.1 N at 50 N; dart 2 m: 17.7 N at 50 N; dart 3 m: 14.4 N at 50 N; dart 4.5 m: 12.4 N at 50 N. Cap the tow by line out: below 40 N inside 0.9 m and 50 N inside 1.2 m.
