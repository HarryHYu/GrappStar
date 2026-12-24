"""The seven small pieces on one plate.  python pieces.py [slice]"""
import os,sys,json,tempfile,zipfile; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../one_scoop',H+'/../anchor_c']
from scoop_cad import *; from shapely.geometry import box, Polygon; from shapely.ops import unary_union
U=lambda *m:trimesh.boolean.union(list(m),engine='manifold'); X=lambda a,*b:trimesh.boolean.difference([a,*b],engine='manifold'); EX=trimesh.creation.extrude_polygon
def plough_par(): return par(.25,L=42.,W=28.,rear=.45,nose=2.5,ang=22.,hinge=4.,Ls=76.,ts=3.,tw=2.4,h0=5.5,h1=3.6,web=18.,keel=1.8,edge=.8,lean=11.)      # the proportions of the 250 g rival, 0.28 of its size
def flat_par(): return par(.25,ang=25.,hinge=40*.25,Ls=225*.25)                                                      # angle, joint and arm of the older light scoop, one piece
def plough():
    p=plough_par(); b,a,_=parts(p); m=U(b,a); m.apply_transform(to_print(p)); z=trimesh.transform_points([[0,0,0]],to_print(p))[0,2]+.5; k=trimesh.creation.box((300,300,200)); k.apply_translation([0,0,z+100]); m=trimesh.boolean.intersection([m,k],engine='manifold'); m.apply_translation([0,0,-z]); return m
def prop(m):
    """a thin post beside the plough's long arm, only for printing: without it 3 N at the nozzle move the top by 4.7 mm. Three little bridges hold the arm, they snap off. The plough itself stays as it is"""
    lo,hi=m.bounds; x,y=hi[0]+9,(lo[1]+hi[1])/2; t=.8; H=hi[2]-lo[2]-1; o=[m]
    for s in (0,1): a=[(-7.5,0),(7.5,0),(4.5,H),(-4.5,H)]; q=EX(Polygon(a),2*t); q.apply_transform([[1,0,0,0],[0,0,-1,t],[0,1,0,0],[0,0,0,1]]); q.apply_transform(trimesh.transformations.rotation_matrix(s*np.pi/2,[0,0,1])); q.apply_translation([x,y,lo[2]]); o.append(q)
    for z in (52,66,77): c=m.section(plane_origin=[0,0,lo[2]+z+.6],plane_normal=[0,0,1]).bounds; q=trimesh.creation.box(bounds=[[c[1,0]-.4,y-.6,lo[2]+z],[x,y+.6,lo[2]+z+1.2]]); o.append(q)
    return U(*o)
def plate():                                                       # 40 wide, 25 high, hole one third up, printed flat
    return EX(box(0,0,40,25).difference(Point(20,8.5).buffer(1.)),3.)
def block():                                                       # a tray for 50 g of coins, hole in the front wall
    m=X(EX(box(0,0,44,44),6.),EX(box(1.6,1.6,42.4,42.4),7.).apply_translation([0,0,1.4])); h=trimesh.creation.cylinder(.9,8,sections=20); h.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); h.apply_translation([43,22,4.]); return X(m,h)
def guide():                                                       # rides on the rim of the tin, cord runs over the round top; printed on its side, so the round is smooth
    t=Point(0,0).buffer(9,64).intersection(box(-9,0,9,9)); body=unary_union([t,box(-9,-16,9,0)]).difference(box(-4.5,-17,5.5,-4)); return EX(body,14.)
def flat():                                                        # a 3 mm hole in one wing tells it from the scoop
    p=flat_par(); m,T=piece(p); c=trimesh.creation.cylinder(1.5,20,sections=24); c.apply_translation([.35*p['L'],.24*p['W'],0]); c.apply_transform(T); return X(m,c)
def every():
    return [('scoop',piece(par(.25))[0]),('small_scoop',piece(par(.18))[0]),('flat_scoop',flat()),('plough',plough()),('plate',plate()),('block',block()),('guide',guide())]
def layout():
    P=every(); at={'block':(0,0),'plate':(60,0),'guide':(60,40),'scoop':(0,62),'flat_scoop':(45,75),'small_scoop':(92,75),'plough':(110,20)}; o=[]
    for n,m in P: m=m.copy(); m.apply_translation(-m.bounds[0]); m.apply_translation([*at[n],0]); o.append((n,m))
    a=np.vstack([m.bounds for _,m in o]); c=(a.min(0)+a.max(0))/2; [m.apply_translation([128-c[0],128-c[1],0]) for _,m in o]; return o
if __name__=='__main__':
    P=layout(); J={}
    for i,(n,m) in enumerate(P):
        near=min(np.linalg.norm(np.maximum(0,np.maximum(m.bounds[0]-q.bounds[1],q.bounds[0]-m.bounds[1]))[:2]) for k,q in P if k!=n); J[n]=round(m.volume*RHO,2); print(f'{n:12s} {m.volume*RHO:5.1f} g size {np.round(m.extents,1)} closed {m.is_volume} bodies {m.body_count} gap {near:.0f} mm')
    trimesh.util.concatenate([m for _,m in P]).export(H+'/table_test_plate.stl'); json.dump(J,open(H+'/grams.json','w'))
    if 'slice' in sys.argv:
        R=os.path.abspath(H+'/../../..'); sys.path.insert(0,R+'/base'); from tools import ready_to_print as T
        with tempfile.TemporaryDirectory(dir=R) as d:
            f=d+'/table_test_plate_PLA.3mf'; P=[(n,prop(m) if n=='plough' else m) for n,m in P]; T.write(f,[(n,m.vertices,m.faces) for n,m in P],None)      # the post is only in the print file, not in the STL and the grams
            with zipfile.ZipFile(f,'a') as z: z.writestr('Metadata/model_settings.config','<config>'+''.join(f'<object id="{2*i+2}"><metadata key="name" value="{n}"/></object>' for i,(n,_) in enumerate(P))+'</config>')
            j=T.Job(os.path.relpath(f,R),'PLA',brim=['scoop','small_scoop','flat_scoop','plough'],brim_mm=4.,walls=2,infill=100,more={'layer_height':'0.24'},out=os.path.relpath(H,R)); T.make(j); r=T.check(j,pictures=H+'/img')
        json.dump(r,open(H+'/slicer.json','w'),indent=1); print({k:r.get(k) for k in ('time_h','grams','printed_box','filled','supports','on_the_plate_mm2','warnings','notes','bad')})
