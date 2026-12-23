"""Shaded pictures of the launcher from the side and from above (transparent PNG), 4 dots per mm, for the sheet."""
import numpy as np, json
from PIL import Image, ImageDraw
from model import *
COL={"PLA":(214,206,190),"PPA-CF":(86,92,98),"TPU":(226,120,60),"bought":(150,160,170)}
SPEC={"launch_dart":(196,72,54),"base_jetson":(70,120,84),"motor_gearbox":(170,176,182),"launch_spring":(120,130,140)}
S=4; SS=2; L=np.array([.35,-.55,.76]); L/=np.linalg.norm(L)
def view(ax,depth,lo,hi,fn,skip=(),only=None,light=L):
    k=S*SS; W,HH=int((hi[0]-lo[0])*k),int((hi[1]-lo[1])*k); T=[];D=[];C=[]
    for n,r in J["rows"].items():
        if n.startswith(("launch_line","winch_line","motor_shear","motor_disc_s","motor_wheel_p")) or n.startswith(skip) or (only and not n.startswith(only)): continue
        v,f=posed(n); t=v[f]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); l=np.linalg.norm(nn,axis=1); ok=l>1e-9; t,nn=t[ok],nn[ok]/l[ok,None]
        see=nn[:,depth[0]]*depth[1]>0; t,nn=t[see],nn[see]
        c=np.array(next((SPEC[q] for q in SPEC if n.startswith(q)),COL[r["material"]])); sh=.5+.5*np.clip(nn@light,0,1)
        T.append(t[:,:,ax]); D.append((t[:,:,depth[0]]*depth[1]).max(1)*.2+(t[:,:,depth[0]]*depth[1]).mean(1)*.8); C.append((c[None]*sh[:,None]).clip(0,255).astype(int))
    T,D,C=np.concatenate(T),np.concatenate(D),np.concatenate(C); o=np.argsort(D); im=Image.new("RGBA",(W,HH),(0,0,0,0)); d=ImageDraw.Draw(im)
    X=(T[...,0]-lo[0])*k; Y=(hi[1]-T[...,1])*k
    for i in o: d.polygon([(X[i,j],Y[i,j]) for j in range(3)],fill=tuple(C[i])+(255,))
    im=im.resize((W//SS,HH//SS),Image.LANCZOS); im.save(fn); print(fn,im.size,"mm",lo,hi)
if __name__=="__main__":
    view([0,2],(1,-1),(-262,-176),(242,236),"side.png",light=np.array([.35,-.7,.62]))
    view([0,1],(2,1),(-262,-90),(242,224),"top.png")
