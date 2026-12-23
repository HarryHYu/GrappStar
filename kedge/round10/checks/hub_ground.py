"""how much of the drill unit's thick part (hub, neck) is under the ground at each arm angle, measured in the out37 meshes.
hub = everything of the auger at pod x < 45.5 (hub + neck); also the arm. Ground z = -21, pivot (50, 11)."""
import os
import numpy as np, trimesh, math, sys
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37/"
def M(n): z=np.load(O+n+".npz"); return trimesh.Trimesh(z["v"],z["f"],process=True)
aug=M("drill_leg_L_auger"); arm=M("drill_leg_L")
for deg in (49.75,52.5,55,57.5,60):
    t=math.radians(deg); c,s=math.cos(t),math.sin(t); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    # keep the part of the auger with pod x < 45.5
    hub=aug.slice_plane([45.47,0,0],[-1,0,0],cap=True)
    h=hub.copy(); h.vertices=h.vertices@R.T+[50,0,11]
    low=-21-h.bounds[0,2]
    u=h.slice_plane([0,0,-21],[0,0,-1],cap=True)
    V=u.volume if len(u.faces) else 0
    # projected area on the plane square to the drill axis of the buried hub part beyond the core (r 4.8) that the thread's own way (r 8) does not cover
    a=arm.copy(); a.vertices=a.vertices@R.T+[50,0,11]
    # sample: axis stations, ring points
    ax=np.linspace(33,45.4,125); ph=np.linspace(0,2*np.pi,181)[:-1]
    XE0,XR=36.47,45.47
    r=np.where(ax<=XE0,9.35,4.8+(9.35-4.8)*(1+np.cos(np.pi*(ax-XE0)/(XR-XE0)))/2)
    # front facing (axial) buried area = sum over stations of -dr * r * dphi where buried
    A=0;A8=0
    for i in range(len(ax)-1):
        for p in ph:
            y,z=r[i]*np.cos(p),r[i]*np.sin(p); wz=11-s*ax[i]+c*z
            if wz<-21:
                dA=(r[i]-r[i+1])*(r[i]+r[i+1])/2*(ph[1]-ph[0]); A+=dA
                if r[i]>8: A8+=dA
    # the hub's flat end counted in ax<=XE0 (no step)
    print(f"{deg:6.2f} deg: hub corner {low:4.1f} mm under, arm lowest {-21-a.bounds[0,2]:5.1f}, buried hub+neck volume {V:6.0f} mm3, axial area over the core {A:5.0f} mm2, of it outside the thread's Ø16 {A8:4.0f} mm2, tip depth {102.63*s-32:4.1f}, in soil {102.63-32/s:4.1f}")
