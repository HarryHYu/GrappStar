"""img/scoop.png  python pictures.py"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../anchor_c'); os.chdir(H)
from scoop_cad import *; import importlib.util
s=importlib.util.spec_from_file_location('pc',H+'/../anchor_c/pictures.py'); pc=importlib.util.module_from_spec(s); s.loader.exec_module(pc); plt=pc.plt; plt.rcParams['font.family']=['Liberation Sans']
p=par(); m=solid(p); q,_=piece(p); e=eye(p); BL,OR='#257de0','#f47230'
def ball(c,r): k=trimesh.creation.cylinder(r,3.5,sections=24); k.apply_translation(c); return k
def coin(c): k=trimesh.creation.cylinder(11,3,sections=24); k.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); k.apply_translation(c); return k
C=[ball([p['L']-30*p['s'],0,2.2],11*p['s'])]+[coin(e+np.array([-16,k*(p['ts']/2+1.6),-7]))for k in(-1,1)]
f=plt.figure(figsize=(13,5.2)); a=math.radians(0)
tip=np.array([p['L'],0,0]); th=math.atan2(e[2],e[0]-tip[0]); R=trimesh.transformations.rotation_matrix(th,[0,1,0])       # stands on nose and line end
for i,(x,v,t,z) in enumerate((([(m,BL)]+[(c,OR) for c in C],(20,-62),'Ready to dig: on nose and line end',1.45),([(q,BL)],(12,-40),'How it prints: standing on its rear edge',1.35))):
    ax=f.add_axes([.0+.56*i,.0,.56-.12*i,.92],projection='3d'); pc.draw(ax,x,R if i==0 else None,view=v,z=z); f.text(.03+.58*i,.93,t,fontsize=14,weight='bold')
for t,(x,y) in {'hoop':(.325,.66),'10 g of coins':(.245,.25),'front edges thin:\n3 sheets of paper':(.10,.33),'2 x 5 g of coins':(.40,.31),'cord here':(.436,.165)}.items(): f.text(x,y,t,fontsize=12)
f.savefig('img/scoop.png',dpi=110)
