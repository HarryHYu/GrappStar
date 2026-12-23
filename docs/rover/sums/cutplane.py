"""Cut through the launcher in the rope's plane, and the yoke's hole seen along the rail (from the meshes)."""
import numpy as np
from PIL import Image, ImageDraw
from model import *
def cut(axis_pt, n, eu, ev, box, fn, S=4, state="home", names=None, col=None):
    """section of all parts with the plane through axis_pt, normal n; even-odd fill part by part from the cut segments"""
    W,Hh=int((box[1]-box[0])*S),int((box[3]-box[2])*S); im=Image.new("RGB",(W,Hh),(255,255,255)); out={}
    for name,r in J["rows"].items():
        if name.startswith(("launch_line","winch_line","launch_dart","motor_shear")) or (names and not name.startswith(names)): continue
        v,f=posed(name,state); d=(v-axis_pt)@n; t=d[f]; m=(t.min(1)<0)&(t.max(1)>0)
        if not m.any(): continue
        segs=[]
        for q,e in zip(v[f[m]],t[m]):
            p=[q[i]+(q[(i+1)%3]-q[i])*e[i]/(e[i]-e[(i+1)%3]) for i in range(3) if e[i]*e[(i+1)%3]<0]
            if len(p)==2: segs.append([((x-axis_pt)@eu,(x-axis_pt)@ev) for x in p])
        s=np.array(segs)
        if (s[...,0].max()<box[0]) or (s[...,0].min()>box[1]) or (s[...,1].max()<box[2]) or (s[...,1].min()>box[3]): continue
        mask=np.zeros((Hh,W),bool); ys=box[3]-(np.arange(Hh)+.503)/S
        for i,yv in enumerate(ys):
            a,b=s[:,0],s[:,1]; k=(a[:,1]<=yv)!=(b[:,1]<=yv)
            if not k.any(): continue
            xs=np.sort(a[k,0]+(yv-a[k,1])*(b[k,0]-a[k,0])/(b[k,1]-a[k,1]))
            for x0,x1 in zip(xs[::2],xs[1::2]): mask[i,max(0,int(np.ceil((x0-box[0])*S-.5))):max(0,int(np.ceil((x1-box[0])*S-.5)))]=True
        out[name]=mask; c=np.array(im); h=abs(hash(name))%360; import colorsys,zlib; h=(zlib.crc32(name.encode())%360)/360; c[mask]=[int(255*q) for q in colorsys.hls_to_rgb(h,.62,.45)]; im=Image.fromarray(c)
    im.save(fn); return out
if __name__=="__main__":
    ex,ey,ez=np.eye(3)
    for y in (131.,138.5,146.): o=cut(np.array([0,y,0.]),ey,ex,ez,(-265,245,-176,236),f"cut_y{y:.0f}.png",S=3); print(y,sorted(o))
    c,s=.829,.559; eu=np.array([c,0,s]); ew=np.array([-s,0,c])
    v,f=posed("launch_carriage_yoke"); u=v@eu; print("yoke along the rail",u.min().round(1),u.max().round(1),"y",v[:,1].min().round(1),v[:,1].max().round(1),"w",(v@ew).min().round(1),(v@ew).max().round(1))
    for du in (3,10,18):
        p=eu*(u.min()+du)+ey*138.5; o=cut(p,eu,ey,ew,(-60,60,20,110),f"yoke_{du}.png",S=6,names=("launch_carriage","launch_rail")); print(du,list(o))
