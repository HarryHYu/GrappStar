"""What breaks first when the leg motor works in the PLAIN PLASTIC dart, and at which current to let go.  python strength.py -> strength.txt
Formulas and links of kedge/calc37.py ("leg drive chain"), with the numbers for PLA: 40 MPa in the layers, 15 across. CALCULATED."""
import math, json; o = []; say = lambda t: (o.append(t), print(t))
r, e = 1.5, 1.0; w = math.sqrt(r*r-e*e); L = 9.5-(9.94/2+.2+.15)-.3-.1; L = 3.58; FE = json.load(open("../../../kedge/phys37/legfe37.json"))["res"]["CCW (righting)"]; ring = max(FE["across_z_tension"][0], FE["across_z_shear"][0])
bare = 40*L*w*w/2/1000; fric = 40*L*w*(w/2+.25*(e+r))/1000; tors = math.pi*5.74**3*(1-(3.1/5.74)**4)/16*9/1000; cheek = 305*15/ring/1000
say(f"one side carries at most: socket of the six-sided piece on the steel shaft {bare:.2f} N m (rubbing not counted) to {fric:.2f} (counted); the piece twists off at {tors:.2f}; ear of the leg {cheek:.2f}")
for t, n in ((.06, "lifting the plastic dart"), (.07, "after it has fallen on its belly"), (.115, "cable pulls with 80 g"), (.21, "leg blocked, motor at its assumed limit")):
    say(f"{n:44s} {t:.3f} N m: both sides alike, reserve {bare/(t/2):.1f} to {fric/(t/2):.1f}; one side takes 70 %: {bare/(t*.7):.1f} to {fric/(t*.7):.1f}")
I = lambda t, s=.21: 23+(180-23)*t/s; say(f"current: free 20 to 27 mA (measured), blocked about 180 (measured). Lifting: about {I(.06):.0f} mA with a motor of 0.21 N m, {I(.06,.1):.0f} with one of 0.10. 120 mA with a motor of 0.21 is {.21*(120-23)/157:.2f} N m")
open("strength.txt", "w").write("\n".join(o)+"\n")
