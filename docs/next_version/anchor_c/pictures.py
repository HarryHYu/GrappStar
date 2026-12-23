"""Makes the three pictures in img/."""
from cad import *; from design import *; import validate as va
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
BL,OR,AQ,INK,SOFT='#257de0','#f47230','#00b894','#222222','#777777'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#aaaaaa','text.color':INK,'xtick.color':SOFT,'ytick.color':SOFT,'axes.labelcolor':INK})
from matplotlib.colors import to_rgb
def draw(ax,ms,T=None,view=(22,-60),z=1.25):
    tri=[];col=[];al=[]
    for m,c in ms:
        v,f=trimesh.remesh.subdivide_to_size(m.vertices,m.faces,7); v=v if T is None else trimesh.transform_points(v,T); al.append(v)
        n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        s=.5+.5*np.clip(n@np.array([.25,-.45,.86]),0,1); tri.append(v[f]); col.append(np.outer(s,to_rgb(c)))
    ax.add_collection3d(Poly3DCollection(np.vstack(tri),facecolors=np.vstack(col),edgecolors=np.vstack(col),linewidths=.2))
    a=np.vstack(al); c=(a.min(0)+a.max(0))/2; r=(a.max(0)-a.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r);ax.set_box_aspect((1,1,1),zoom=z);ax.set_axis_off();ax.view_init(*view)
def parts():
    p=SIZES['large']; b,a,g,e=assembled(p); m,T,pr=poses(b,a,20,p); up=[t[2,2] for t in T]; dn=[(t[:3,:3]@[1.,0,0])[2] for t in T]
    lie=[('Lands flat (34 %)',max(range(len(T)),key=lambda i:up[i])),('Lands on its side (2 x 27 %)',min(range(len(T)),key=lambda i:abs(np.degrees(np.arcsin(up[i]))-13))),('Stands on its tail (13 %)',max(range(len(T)),key=lambda i:dn[i]))]
    f=plt.figure(figsize=(13,8.4)); f.text(.02,.955,'Two flat prints, hooked into each other. No screws.',fontsize=16,weight='bold')
    A=[(b,BL),(a,OR)]
    ax=f.add_axes([0,.40,.48,.53],projection='3d'); m1=trimesh.load('stl/large_one_plate.stl'); s=m1.split(); s=sorted(s,key=lambda q:-q.volume); draw(ax,[(s[0],BL),(s[1],OR)],view=(50,-65)); f.text(.10,.42,'As printed: blade 65 g, arm 36 g',fontsize=12)
    ax=f.add_axes([.48,.40,.5,.53],projection='3d'); draw(ax,A,view=(24,-55),z=1.35)
    f.text(.56,.42,'Put together, 25 x 17 x 21 cm, with 20 g of coins on the nose 121 g',fontsize=12)
    for t,(x,y) in {'horn: rolls it off its back':(.51,.86),'line goes here':(.79,.66),'nose, coins on top':(.79,.50)}.items(): f.text(x,y,t,color=SOFT)
    for i,(n,k) in enumerate(lie):
        ax=f.add_axes([.01+.33*i,.03,.32,.34],projection='3d'); draw(ax,A,T[k],view=(14,120 if i==1 else -60),z=1.2); f.text(.09+.33*i,.02,n,fontsize=12)
    f.savefig('img/parts.png',dpi=110); plt.close(f)
def side(p):
    g,e=arm2d(p); bl=box(0,-p['tc'],p['L'],-p['tc']+p['tp']); return g,bl
def dig():
    p=SIZES['large']; a=ours(p); r=pull(a,SOILS['dry sand, middle'],1.01,start=on_ground(a)); g,bl=side(p)
    f,(ax,b)=plt.subplots(2,1,figsize=(12,8.6),height_ratios=(1,1.25)); f.subplots_adjust(left=.08,right=.97,top=.92,bottom=.08,hspace=.38)
    ax.axhspan(-230,0,color='#efe4cf',lw=0); ax.axhline(0,color='#b59f77',lw=1.5)
    for x in (.001,.15,.4,.7,1.0):
        k=min(int(x/.0015),len(r['T'])-1); th=r['fluke'][k]; X=1000*r['move'][k]+x*330+(0 if x<.1 else 170); Z=-1000*r['depth'][k]
        for q,c in ((g,OR),(bl,BL)):
            q=af.translate(af.rotate(q,th,origin=(p['xb'],0)),X-p['xb'],Z); ax.fill(*q.exterior.xy,color=c,lw=0)
        ax.text(X+(60 if x>.1 else 90),205,f"pulled {x*100:.0f} cm\n{r['T'][k]:.0f} N",ha='center',va='bottom')
    ax.set_aspect('equal'); ax.set_ylim(-230,290); ax.set_xlim(-130,1800); ax.set_xticks([]); ax.set_yticks([0,-100,-200],['ground','10 cm','20 cm']); ax.set_title('Large size in dry sand, simulated. The line pulls to the right. (Pictures moved apart sideways.)',loc='left',weight='bold')
    for n,c in (('large',BL),('middle',OR),('small',AQ)):
        q=ours(SIZES[n]); r=pull(q,SOILS['dry sand, middle'],1.21,start=on_ground(q)); b.plot(r['pull']*100,r['T'],color=c,lw=2)
        b.text(121.5,r['T'][-1],f"{n}, {dict(small=37,middle=70,large=121)[n]} g",va='center')
    b.fill_between([60,120],58,90,color='#dddddd',lw=0,zorder=0); b.plot([60,120],[75,75],color=INK,lw=1.5,ls='--'); b.text(90,101,'rival plough, 250 g, highest pull between\n60 and 120 cm: 58 to 90 N, average 75, measured',ha='center',va='center')
    b.set_xlim(0,138); b.set_ylim(0,125); b.set_xlabel('cm pulled'); b.set_ylabel('force on the line, N'); b.grid(axis='y',color='#e6e6e6'); b.set_axisbelow(True)
    b.set_title('Force while it digs in, dry sand, simulated (typical error of the simulation: 1.4 to 1.5 times)',loc='left',weight='bold')
    f.savefig('img/dig.png',dpi=110); plt.close(f)
def check():
    o=[va.one((j,va.PAR)) for j in range(9)]; f,ax=plt.subplots(figsize=(8.6,6.6)); L=np.array([12,9000]); ax.fill_between(L,L/1.5,L*1.5,color='#eeeeee',lw=0); ax.plot(L,L,color=SOFT,lw=1)
    grp=(('ship anchor model, 0.6 kg (AC-14)',range(0,4),BL),('4.5 kg model, two arms (MA5P)',(4,),OR),('Stevpris model, 34 cm blade',range(5,9),AQ))
    for n,J,c in grp: ax.scatter([o[j]['m']['F'] for j in J],[o[j]['F'] for j in J],s=80,color=c,edgecolor='white',lw=1.5,label=n,zorder=3)
    q=pull(rival(),SOILS['dry sand, middle'],1.21); r=q['T'][q['pull']>=.6].max(); ax.scatter([75],[r],s=90,marker='D',color=INK,edgecolor='white',zorder=3,label='rival plough (not used for fitting)')
    ax.set_xscale('log');ax.set_yscale('log');ax.set_xlim(12,9000);ax.set_ylim(12,9000);ax.set_xlabel('measured by others, N');ax.set_ylabel('simulated, N'); ax.legend(frameon=False,loc='upper left')
    ax.text(600,190,'grey band: within 1.5 times',color=SOFT); ax.set_title('Does the simulation meet real drag tests?',loc='left',weight='bold'); f.tight_layout(); f.savefig('img/check.png',dpi=110); plt.close(f)
def together():
    """side view of the hook, middle size, three steps, and the finished piece from above"""
    plt.rcParams['font.family']=['Liberation Sans']
    p=SIZES['middle']; g,e=arm2d(p); tc=p['tc']; b=[box(0,-tc,p['s0'],0),box(p['s1'],-tc,p['L'],0)]; c=(p['s0'],0)
    f=plt.figure(figsize=(13,3.7)); T=['1  Tilt the arm. Hook down\nthrough the slot','2  Push the hook back\nunder the blade','3  Swing the arm down\nuntil its toe lies on the blade']
    for i,(dx,dy,ro) in enumerate(((8,13,24),(3,2,8),(0,0,0))):
        ax=f.add_axes([.005+.185*i,.02,.18,.78]); q=af.translate(af.rotate(g,ro,origin=c),dx,dy); ax.fill(*q.exterior.xy,color=OR,lw=0)
        for z in b: ax.fill(*z.exterior.xy,color=BL,lw=0)
        ax.set_xlim(-8,85); ax.set_ylim(-26,72); ax.set_aspect('equal'); ax.set_axis_off(); ax.set_title(T[i],fontsize=11,loc='left')
    bb,a,_,_=assembled(p); ax=f.add_axes([.56,-.08,.44,1.12],projection='3d'); draw(ax,[(bb,BL),(a,OR)],view=(30,-62),z=1.35)
    for t_,(x,y) in {'4  Cord through the small holes\n    beside the toe, twice round, knot':(.555,.04),'5  Coins, tape, in front of the arm':(.80,.13),'pull cord here':(.89,.48),'horn':(.70,.93)}.items(): f.text(x,y,t_,fontsize=11)
    f.savefig('img/put_together.png',dpi=130); plt.close(f)
if __name__=='__main__': together(); parts(); dig(); check()
