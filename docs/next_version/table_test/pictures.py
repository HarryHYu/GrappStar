"""img/setup.png, img/pieces.png   python pictures.py"""
from pieces import *; import importlib.util, matplotlib.patches as mp
s=importlib.util.spec_from_file_location('pc',H+'/../anchor_c/pictures.py');pc=importlib.util.module_from_spec(s);s.loader.exec_module(pc);plt=pc.plt;plt.rcParams['font.family']=['Liberation Sans']; os.chdir(H)
BL='#257de0';GR='#555555'
f,ax=plt.subplots(figsize=(12,4.6)); ax.set_aspect('equal'); ax.set_axis_off()
ax.add_patch(mp.Rectangle((0,0),320,45,color='#efe4cf',lw=0)); ax.plot([-2,-2,322,322],[52,-2,-2,52],color=GR,lw=4); ax.add_patch(mp.Rectangle((-60,-22),386,18,color='#d9c3a0',lw=0)); ax.text(-55,-16.5,'table',fontsize=11,color='#333333')
p=par(.25); from shapely import affinity as af
b,a,h=parts(p); e=eye(p); th=math.degrees(-math.atan2(e[2],e[0]-p['L']))
def sil(m): 
    q=m.copy(); t=[Polygon(x) for x in q.triangles[:,:,[0,2]]]; return unary_union([x.buffer(.01) for x in t if x.area>1e-6])
P=unary_union([sil(b),sil(a),*[sil(x) for x in h[:-1]]])
for X0,al,dz in ((30,1.,-6),(215,.45,-26)):
    q=af.rotate(P,th if al==1 else -14,origin=(p['L'],0)); q=af.translate(q,X0-p['L']+40,45+dz); ax.fill(*q.exterior.xy,color=BL,alpha=al,lw=0); E=af.rotate(Point(e[0],e[2]),th if al==1 else -14,origin=(p['L'],0)); E=af.translate(E,X0-p['L']+40,45+dz)
    if al==1: ax.plot([E.x,318],[E.y,61],color='#222222',lw=1.2)
g=[Polygon([(-9,0),(9,0),(9,-16),(5.5,-16),(5.5,-4),(-4.5,-4),(-4.5,-16),(-9,-16)]),Point(0,0).buffer(9).intersection(box(-9,0,9,9))]; g=af.translate(unary_union(g),322,52); ax.fill(*g.exterior.xy,color='#444444',lw=0)
ax.plot([322,328,331,331],[61,59,52,-75],color='#222222',lw=1.2); ax.add_patch(mp.Polygon([(314,-75),(348,-75),(343,-118),(319,-118)],color='#f47230',lw=0)); ax.add_patch(mp.Rectangle((300,-150),66,10,color='#bbbbbb',lw=0))
for t,x,y,ha in (('start: nose 5 mm deep, line end on the salt',5,95,'left'),('after 20 cm',228,72,'left'),('guide on the rim',338,66,'left'),('cup. Pour salt in slowly',355,-100,'left'),('towel on a stool, 25 cm below',372,-149,'left'),('salt 45 mm deep, up to 5 mm under the rim',5,8,'left')): ax.text(x,y,t,ha=ha,fontsize=12,color='#222222')
ax.annotate('',(268,-9),(68,-9),arrowprops=dict(arrowstyle='<->',color=GR)); ax.text(168,-19.5,'20 cm of way',ha='center',fontsize=11)
ax.set_xlim(-62,560); ax.set_ylim(-155,105); f.savefig('img/setup.png',dpi=120,bbox_inches='tight'); plt.close(f)
N=[('scoop','scoop',BL),('plough','plough','#f47230'),('plate','plate','#f2a600'),('block','block (tray for coins)','#777777'),('guide','guide','#444444'),('small_scoop','small scoop','#6aabf1'),('flat_scoop','flat scoop (has a hole)','#00b894')]; D=dict(every())
f=plt.figure(figsize=(13,2.0))
for i,(k,n,c) in enumerate(N): a_=f.add_axes([i/7,.1,1/7,.85],projection='3d'); m=D[k]; pc.draw(a_,[(m,c)],view=(25,-50),z=1.35); f.text((i+.5)/7,.04,n,ha='center',fontsize=12)
f.savefig('img/pieces.png',dpi=110)
