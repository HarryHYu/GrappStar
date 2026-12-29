"""The two checks of the sand law against measurements by others (see ../PREDICTION.md).   python checks.py"""
import numpy as np
from toysim import *
def roll(W,r,b,K,lam,mu,z_rel=None):
    h=np.zeros(NX); x=-.7; z=r; v=.02; w=v/r; dt=.002; F=[]; Z=[]
    for i in range(int(min(1.2,6*r)/(v*dt))):
        Fx,Fz,T=wheel_force(h,x,z,v,0,w,r,b,K,lam,mu,0.0,dt)
        z-=max(-2e-4,min(2e-4,(W-Fz)/(K*b*r*4))); w-=max(-.05,min(.05,T/(mu*W*r+1e-9)*.2*v/r)); x+=v*dt*1
        if x>-.7+3*r: F.append(-Fx/W); Z.append((surface(h,x)-(z-r))/r)
    return np.mean(F),np.mean(Z)
print('drag/load of a free wheel; measured by others (1.2 m wheel, loose sand): 0.27 0.43 0.48 at 0.15 0.27 0.37 radii')
for r,b in ((.0375,.03),(.06,.048),(.2,.1)):
    for zr in (.15,.27,.37):
        W=5.0*(r/.0375)**3; K=.4e6
        lo,hi=W/200,W*200
        for it in range(14):
            m=(lo*hi)**.5; d,z=roll(m,r,b,K,.9,.6)
            if z<zr: lo=m
            else: hi=m
        print('r',r,'depth %.2f drag %.2f  load %.1f N'%(z,d,m),flush=True)
print('LOCKED wheel 17 x 4 cm, 24.5 N each (measured by others: drag 0.9 (0.8-1.0) x weight, sinks 33 mm)')
for seed in range(1,7):
    c=Car(10,.17,0,seed,b_rel=4/17,clear=1.3,wb_rel=2.4); c.run(.8,'free'); s0=c.sink(); x0=c.d.qpos[0]; k=c.m*G/.004; F=[]
    def f(s,t):
        v=-max(0.0,k*(.02*t+(s.d.qpos[0]-x0))); F.append(v); return v
    c.run(20,'block',pull=f); print(' K %.2g mu %.2f: drag/W %.2f, sinks %.0f mm at rest, %.0f mm after 40 cm'%(c.K,c.mu,-np.mean(F[len(F)//2:])/(c.m*G),s0*c.r*1000,c.sink()*c.r*1000))
