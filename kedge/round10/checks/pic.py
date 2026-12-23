"""small picture maker: meshes -> shaded orthographic view (no 3D card needed), labels, before/after pairs from the same view"""
import numpy as np, trimesh, manifold3d as m3
from PIL import Image, ImageDraw, ImageFont
def font(s,b=True): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"%("-Bold" if b else ""),s)
def man(m): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
def tm(M): o=M.to_mesh(); return trimesh.Trimesh(np.asarray(o.vert_properties)[:,:3],np.asarray(o.tri_verts),process=False)
def half(m,axis,at,keep="below"):
    """cut away one side of the plane axis=at; returns (rest, faces lying in the cut)"""
    n=np.zeros(3); n[axis]=1 if keep=="above" else -1
    r=tm(man(m).trim_by_plane(tuple(n),float(at)*n[axis])); c=np.abs(r.triangles[:,:,axis]-at).max(1)<1e-3; return r,c
def crop(m,lo,hi): return tm(man(m)^m3.Manifold.cube([float(b-a) for a,b in zip(lo,hi)]).translate([float(v) for v in lo]))
class View:
    """right, up: the picture's axes in the world; centre: world point in the middle; ppm: pixels a mm"""
    def __init__(s,right,up,centre,w,h,ppm):
        s.r=np.array(right,float)/np.linalg.norm(right); u=np.array(up,float); u-=u@s.r*s.r; s.u=u/np.linalg.norm(u); s.n=np.cross(s.r,s.u); s.c=np.array(centre,float); s.w,s.h,s.k=w,h,ppm
    def px(s,p): d=np.asarray(p,float)-s.c; return s.w/2+(d@s.r)*s.k, s.h/2-(d@s.u)*s.k
    def draw(s,items,bg=(255,255,255)):
        """items: (mesh, colour, faces in a cut or None)"""
        Z=np.full(s.w*s.h,-1e9); C=np.tile(np.array(bg,float),(s.w*s.h,1)); L=s.n*0.75+s.u*0.55-s.r*0.35; L/=np.linalg.norm(L); rng=np.random.default_rng(0)
        for m,col,cut in items:
            t=m.triangles; fn=m.face_normals; vis=fn@s.n>-0.02; t=t[vis]; fn=fn[vis]; ct=cut[vis] if cut is not None else np.zeros(len(t),bool)
            A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2*np.clip(fn@s.n,.15,1)*s.k**2*7+6
            for i0 in range(0,len(t),40000):
                a=np.minimum(A[i0:i0+40000],4e6).astype(int); i=np.repeat(np.arange(len(a)),a)+i0; uv=rng.random((len(i),2)); f=uv.sum(1)>1; uv[f]=1-uv[f]
                p=t[i,0]+(t[i,1]-t[i,0])*uv[:,:1]+(t[i,2]-t[i,0])*uv[:,1:]; x,y=s.px(p); d=(p-s.c)@s.n; x=x.astype(int); y=y.astype(int); ok=(x>=0)&(x<s.w)&(y>=0)&(y<s.h); q=(y*s.w+x)[ok]; d=d[ok]; i=i[ok]
                if not len(q): continue
                o=np.lexsort((d,q)); q=q[o]; d=d[o]; i=i[o]; last=np.r_[q[1:]!=q[:-1],True]; q,d,i=q[last],d[last],i[last]; b=d>Z[q]; q,d,i=q[b],d[b],i[b]; Z[q]=d
                sh=0.42+0.58*np.clip(fn[i]@L,0,1); c=np.array(col,float)*sh[:,None]; c[ct[i]]=np.array(col,float)*0.12+np.array([255,168,56])*0.88; C[q]=c
        z=Z.reshape(s.h,s.w); c3=C.reshape(s.h,s.w,3)
        for _ in range(3):                                     # holes between the sample points: a dot with 5 or more nearer neighbours takes the colour of one of them
            N=[(np.roll(np.roll(z,a,0),b,1),a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b]; near=np.sum([q>z+0.4 for q,_,_ in N],0)>=5; zn=z.copy(); cn=c3.copy(); done=~near
            for q,a,b in N: w=(~done)&(q>z+0.4); cn[w]=np.roll(np.roll(c3,a,0),b,1)[w]; zn[w]=q[w]; done|=w
            z,c3=zn,cn
        Z=z.ravel(); C=c3.reshape(-1,3)
        im=Image.fromarray(C.reshape(s.h,s.w,3).clip(0,255).astype(np.uint8)); s.z=Z.reshape(s.h,s.w); return im
def label(im,view,marks,size=20):
    """marks: (text, world point, (dx,dy) of the text in px)"""
    d=ImageDraw.Draw(im); f=font(size)
    for text,p,(dx,dy) in marks:
        x,y=view.px(p); tx,ty=x+dx,y+dy; b=d.multiline_textbbox((tx,ty),text,font=f,anchor="mm",align="center"); 
        ex=min(max(x,b[0]),b[2]); ey=min(max(y,b[1]),b[3]); d.line((ex,ey,x,y),fill=(200,20,20),width=3); d.ellipse((x-5,y-5,x+5,y+5),fill=(200,20,20)); d.rectangle((b[0]-5,b[1]-4,b[2]+5,b[3]+4),fill=(255,255,255),outline=(200,20,20),width=2); d.multiline_text((tx,ty),text,font=f,fill=(20,20,20),anchor="mm",align="center")
    return im
def pair(ims,heads,title,dst,down=False,foot=""):
    w=max(i.width for i in ims); H=54
    W=w if down else sum(i.width for i in ims)+12*(len(ims)-1); T=60+(sum(i.height+H for i in ims) if down else max(i.height for i in ims)+H)+(34 if foot else 0)
    o=Image.new("RGB",(W,T),(255,255,255)); d=ImageDraw.Draw(o); d.text((14,14),title,font=font(28),fill=(20,20,20)); x,y=0,60
    for i,h in zip(ims,heads):
        d.rectangle((x,y,x+i.width,y+H-8),fill=(235,238,243)); d.text((x+14,y+8),h,font=font(24),fill=(30,60,110)); o.paste(i,(x,y+H))
        if down: y+=i.height+H
        else: x+=i.width+12
    if foot: d.text((14,T-30),foot,font=font(18,False),fill=(60,60,60))
    o.save(dst); print(dst,o.size)
