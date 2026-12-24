"""the arms' stops at 75 N (the design pull, not the winch's stall) by a hand sum on the real arm outline.   python stop_sum.py
The rope pulls the dart back, the ground pushes the drills' tips forward: each arm wants to swing past 50 deg and leans with its horn on the body."""
import sys, os, math, numpy as np, trimesh
from shapely.geometry import LineString
z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37/drill_leg_L.npz"); arm=trimesh.Trimesh(z["v"],z["f"],process=False)
y0=arm.bounds[0][1]; yh=18.8-23.0                                  # the horn: from the arm's inner face to |y| 18.8
t=yh-y0
s=arm.section([0,1,0],[0,(y0+yh)/2,0]); P2,T=s.to_2D(to_2D=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,(y0+yh)/2],[0,0,0,1.]])); g=max(P2.polygons_full,key=lambda p:p.area)
af=math.radians(233.0+49.75); u=np.array([math.cos(af),math.sin(af)]); n=np.array([-u[1],u[0]])   # along the stop face; into the horn
n=n if n[0]>0 else -n
def width(r):                                                      # the horn's width behind the face at distance r from the axle
    a=u*r-n*0.3; l=LineString([a,a+n*30]).intersection(g); l=l if l.geom_type=="LineString" else max(l.geoms,key=lambda q:q.length); return l.length
wd={r:width(r) for r in (9,10,11,12,13,14,15,16,17,18)}
print("horn %.2f thick; width behind its face by distance from the axle: "%t+", ".join("%d: %.1f"%kv for kv in wd.items()))
for name,depth,tot in (("today",46.3,75.0),("next round",49.4,75.0)):
    low=32.0+0.62*depth                                            # the push of the ground sits 0.6 of the way down (more push deeper); the axle is 32 over the ground
    M=tot/2*low/1000; 
    r0,r1=11.0,18.5; rc=(r0+r1)/2; F=M*1000/rc; A=(r1-r0)*(t-0.8)  # 0.8: rounded edge
    out=[]
    for r in (9,10,11,12): b=F*(rc-r); w=wd[r]; out.append((6*b/(t*w*w),r))
    sb,rb=max(out); sh=F/(t*wd[rb])
    print("%-10s 75 N: moment on one arm %.2f N m, force on its stop %.0f N at %.1f from the axle; pressure %.1f MPa; bending at the horn's root (r %d) %.1f MPa, shear %.1f, together %.1f MPa: black nylon along its layers holds about 80, so %.1f times"
          %(name,M,F,rc,F/A,rb,sb,sh,math.hypot(sb,1.73*sh),80/math.hypot(sb,1.73*sh)))
print("the bigger check of this round (calc37 on the round 9 dart, not run again): 2.89 N m an arm, 199 N, horn root 28.8 MPa, 2.8 times; next round x %.3f = %.1f times"%((32+.62*49.4)/(32+.62*46.3),2.8/((32+.62*49.4)/(32+.62*46.3))))
