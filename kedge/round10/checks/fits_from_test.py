"""the builder's five measurements -> the numbers to type into the FIT table of kedge_v37.py.   All in mm, measured on the first plastic test print.
   python fits_from_test.py  pin=5.50 shaft=9.00 cover=26.20 tray=22.00 body=22.30  hole_taken_off=0       all six are needed; better: round11/five_sizes.py
pin             small six sided pin, flat to flat                     drawn 5.50
shaft           thick round shaft                                     drawn 9.00
cover           cover with the groove, width at the end on the bed    drawn 26.20
tray            the wider tray, width                                 drawn 22.00
body            the big body, between the two long walls              drawn 22.30
hole_taken_off  what had to be filed out of the leg's six sided hole, across the flats, until the pin went in by hand (0 = it went in)
The sums: what is printed too wide plus what the body is too narrow has to come off, half on each side. Changes under 0.03 are left alone (that is measuring error)."""
import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "round11")); from five_sizes import look, left      # the same questions as the front door, round11/five_sizes.py
DRAWN=dict(pin=5.50,shaft=9.00,cover=26.20,tray=22.00,body=22.30,hole_taken_off=0.0)
ask,_,m=look(sys.argv[1:])                                       # a missing number, a comma, a swapped pair, 55.0 for 5.50: it asks back and stops. "sure" = measured again, it stays
if ask: print("ASK THE STUDENT FIRST:"); print(*(" - "+t for t in ask),sep="\n"); sys.exit(2)
m["hole_taken_off"]=m.pop("filed")
e={k:m[k]-DRAWN[k] for k in DRAWN}; r=lambda v,a,b: round(min(b,max(a,v)),2); s=lambda v:0 if abs(v)<0.03 else v
new=dict(cover_side=r(0.15+s((e["cover"]-e["body"])/2),0.10,0.40), deck1_side=r(0.20+s((e["tray"]-e["body"])/2),0.15,0.25),
         leg_hex=r(max(0.06,0.04+m["hole_taken_off"]/2),0.04,0.15), run=r(0.40+s(e["shaft"])*1.5,0.40,0.60))
old=dict(cover_side=0.15,deck1_side=0.20,leg_hex=0.06,run=0.40)
for k in new: print("%-11s %.2f %s"%(k,new[k],"(as in the file)" if new[k]==old[k] else "<- change (file: %.2f)"%old[k]))
over=[k for k,h in (("cover_side",.40),("deck1_side",.25),("leg_hex",.15),("run",.60)) if new[k]>=h]
if over: print("at its limit, more is not possible in the drawing:",", ".join(over))
g=left(dict(m,filed=m["hole_taken_off"]),new); no=[k for k,v in g.items() if v<0.03]
print("left on each side after the print error: "+", ".join("%s %.2f mm"%x for x in g.items()))
if no: print("STOP: does not go in even so: "+", ".join(no)+". The printer first, then the parts.")
print("\nThe drills, the key, the soft pieces and the camera dummy do not depend on these numbers.")
print("\nto try it without touching the file:  KOV_FIT='%s' python kedge_v37.py OUT"%json.dumps({k:v for k,v in new.items() if v!=old[k]}))
print("The test print is grey plastic. Black nylon comes out a little different: print the small pin and the leg's end in black first, and try them.")
if no: sys.exit(3)
