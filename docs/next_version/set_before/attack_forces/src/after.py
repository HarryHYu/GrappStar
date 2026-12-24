"""Added AFTER reading MACHINE.md: letting go while the motor turns slowly and the rover pulls; leaning screw; line at the spindle's edge.  python3 after.py > after.txt"""
import math
r=math.radians
print("window while the open side looks back, +-30 degrees and +-45, and the speed the rover needs to be 14 mm further in it")
for n in (64,20,10,5): print(f"  {n} turns a minute: {60/n/6:.2f} s, {14/(60/n/6):.0f} mm/s | {60/n/4:.2f} s, {14/(60/n/4):.0f} mm/s")
print("leaning screw 5 degrees: play allows 4.6 along the way out, 2.6 across, so the soil must turn the screw by the rest or the edges bite")
for nm,lat in (("dug garden bed",8),("settled moist garden soil",28),("firm lawn",59)):
    M=lat*.05; N=M/.013; print(f"  {nm}: moment the soil can hold about {M:.1f} N m, edges pressed with up to {N:.0f} N, rubbing 2 x 0.4 x that = {.8*N:.0f} N (upper end; it needs the whole soil to give)")
for z in range(110,-1,-10):
    zn=6+z; a=math.atan2(134-zn,81)
    if (10.2-3.45)*math.tan(a)>4.5: print(f"a tight line touches the turning edge of the spindle from {110-z} mm of 110 mm on"); break
k=.26/(.35-.033); I=lambda t:.033+t/k
print(f"current: if 0.26 N m stands for 0.35 A (8 V), 0.13 N m is {I(.13):.2f} A and 0.25 A is {(.25-.033)*k:.2f} N m; if 0.36 stands for 0.35 A: {.033+.13/(.36/.317):.2f} A and {(.25-.033)*.36/.317:.2f} N m")
print(f"key test: 0.13 N m on the hand key (38 mm arm) is {.13/.038/9.81*1000:.0f} g on a scale at one end; 0.25 is {.25/.038/9.81*1000:.0f} g")
print("feed at 10 N, friction 0.3: theirs (r 9, 30 deg)",round(.09*math.tan(math.atan(8/(2*PI*9))+math.atan(.3/math.cos(r(30)))),3) if (PI:=math.pi) else 0,"drawn (r 11.45, 45 deg)",round(.1145*math.tan(math.atan(8/(2*PI*11.45))+math.atan(.3/math.cos(r(45)))),3))
