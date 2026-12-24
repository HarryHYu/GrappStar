"""THEIR model (../../machine/holds.py), with single inputs changed. Written after own.py was committed.   python3 theirs_changed.py > theirs_changed.txt"""
import sys,math,os,pathlib,numpy as np
sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/"machine"))
import holds as h
from multiprocessing import Pool
def feed45(P,r,mu): t=math.atan(.008/(2*math.pi*r)); return P*r*math.tan(t+math.atan(mu/math.cos(math.radians(45))))
OLD=h.feed; SHP=h.shp; STATE=h.mo.state
def job(a):
    nm,m,share,Tm,r,mu,flank,fric,tq=a; h.feed=feed45 if flank==45 else OLD
    def st(so,sh,L,*b): n,g,T=STATE(so,sh,L,*b); return n*fric,g,T*tq
    h.mo.state=st; h.SO=None
    d=[]
    for w in (0,1): d+=h.go((nm,68,round(h.lift(m)*share,2),Tm,r,mu,w))[1]
    w=[q[1] for q in d]; return a,[round(100*w.count(k)/len(w)) for k in ("in","rover lifts","motor")],round(float(np.median([q[0] for q in d]))),round(float(np.median([q[3] for q in d])),3),round(float(np.percentile([q[2] for q in d],90)),1)
if __name__=="__main__":
    base=(2/3,.13,.009,.3,30,1,1); V=[("as they have it",base),("full lifting force in place of two thirds",(1,)+base[1:]),("true thread: radius 11.45 mm, flanks 45 degrees",(2/3,.13,.01145,.3,45,1,1)),
     ("true thread, friction 0.2",(2/3,.13,.01145,.2,45,1,1)),("true thread, friction 0.45 (dust)",(2/3,.13,.01145,.45,45,1,1)),("true thread, push need x 1.5",(2/3,.13,.01145,.3,45,1.5,1)),("true thread, push need x 0.6",(2/3,.13,.01145,.3,45,.6,1)),("true thread, ground torque x 2",(2/3,.13,.01145,.3,45,1,2)),("true thread, ground torque x 3",(2/3,.13,.01145,.3,45,1,3)),("true thread, motor to 0.25 N m",(2/3,.25,.01145,.3,45,1,1)),("true thread, ground torque x 2, dust, motor to 0.25",(2/3,.25,.01145,.45,45,1,2))]
    J=[(nm,m)+v for nm in ("settled loam","dug bed","firm lawn") for m in (2,3) for _,v in V]
    with Pool(4) as p: R=p.map(job,J)
    i=0; print("two of their three ways of counting (their third has its own friction inside), long point. all the way in / rover lifts / motor stands, of 100; middle depth mm; middle of the largest torque N m; push, 90 of 100 below")
    for nm in ("settled loam","dug bed","firm lawn"):
        for m in (2,3):
            print(h.NAMES[nm],m,"kg")
            for n,_ in V: a,w,d,t,p90=R[i]; i+=1; print(f"   {n:52s} {w[0]:3d} / {w[1]:3d} / {w[2]:3d}   {d:3d} mm  {t}  {p90}")
    print("slope, their lift() and the same with the sign put right (nose down makes it WORSE), N"); 
    for m,L in h.ROV.items():
        f=lambda s:(m+h.EXTRA)*9.81*(math.cos(math.radians(s))*L/2+math.sin(math.radians(s))*.06)/(L+.06)
        print("  ",m,"kg",{s:(round(h.lift(m,s),1),round(f(s),1)) for s in (-15,-10,0,10,15)})
