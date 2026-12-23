"""How much dry sand does the drag test need?  python sandbox.py
Depth: deepest nose in loose sand plus half as much again (the floor must not hold the anchor up). Way: 1.2 m, plus the anchor, plus the wedge of sand it pushes ahead.
Width: blade plus the wedge on both sides (angle 45 - phi/2 from the vertical plane is about 1.2 x depth on each side, half of it counted: GUESS)."""
from design import *; from cad import SIZES
for n,p in SIZES.items():
    a=ours(p); 
    for way in (1.2,.6*p['s']/.8125 if n!='middle' else .6):
        d=max(tipdepth(a,pull(a,SOILS[s],way))[-1] for s in TEST[:3]); D=1.5*d; W=p['W']+1.2*d; L=1000*way+p['L']+1.9*d; v=L*W*D/1e9
        print(f"{n:7s} way {way*100:3.0f} cm: nose {d:3.0f} mm deep, sand {D/10:.0f} cm deep, {W/10:.0f} cm wide, {L/10:.0f} cm long = {v*1000:.0f} litres, {v*1600:.0f} kg, {v*1600/20:.0f} bags of 20 kg")
