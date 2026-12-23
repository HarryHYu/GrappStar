"""Hook-arm scoop anchor. Two flat prints that hook into each other, no screws.
python cad.py   writes the STL files, prints weights, resting positions, stress at 150 N.
Frame: x from the rear edge of the blade to the tip, y square to the blade (y=0 top of the centre strip), z sideways. mm."""
import numpy as np, trimesh, json, os
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity as af
RHO=1.24e-3   # g/mm3 PLA (PPA-CF 1.17e-3)
def par(s=1.0, plate=None, arm=None):
    return dict(s=s, L=168*s, W=166*s, ang=30., Ls=225*s, xb=40*s, rear=.02, tip=.025, mid=(.6,.42), edge=.4, bevel=5*s,
      tp=plate or max(1.8,2.3*s**.7), ta=arm or max(3.6,4.5*s**.5), tc=6.*s**.5, strip=26*s, hs=26*s, he=max(10,11*s),
      s0=24*s, s1=56*s, toe=14*s, toeh=10*s, front=24*s, rib=max(2.4,3.6*s), ribh=11*s, hornx=30*s, horny=155*s, hornw=9*s, eye=4.2, clr=.35)
def arm2d(p):
    a=np.radians(p['ang']); x0=p['xb']; e=np.array([x0+p['Ls']*np.cos(a),p['Ls']*np.sin(a)])
    d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); r=np.array([x0,6*p['s']])
    d=(e-r)/np.hypot(*(e-r)); n=np.array([-d[1],d[0]])
    bar=Polygon([r+n*p['hs']/2-d*6*p['s'],r-n*p['hs']/2-d*6*p['s'],e-n*p['he']/2,e+n*p['he']/2])
    bar=bar.intersection(box(-1e3,0,1e3,1e3))
    c=p['clr']; tc=p['tc']; s0,s1=p['s0']+c,p['s1']-c
    foot=Polygon([(s0,-tc-c),(s0+.95*tc,0),(s0+.95*tc,8*p['s']),(p['s1']+p['front'],3*p['s']),(p['s1']+p['front'],0),(s1,0),(s1,-tc-c)])
    toe=Polygon([(s0-p['toe'],-tc-c),(s1,-tc-c),(s1-8*p['s'],-tc-c-3*p['s']),(s0+3*p['s'],-tc-c-p['toeh']),(s0-p['toe']*.5,-tc-c-p['toeh']*.75),(s0-p['toe'],-tc-c-p['toeh']*.35)])
    horn=LineString([(x0-4*p['s'],8*p['s']),(p['hornx'],p['horny'])]).buffer(p['hornw']/2)
    g=unary_union([bar,foot,toe,horn,Point(*e).buffer(p['he']*.62),Point(p['hornx'],p['horny']).buffer(p['hornw']*.8)]).buffer(2.5*p['s']).buffer(-2.5*p['s'])   # round inner corners
    # rounding must not fill the notch that takes the blade
    g=g.difference(box(-50,-tc-c,s0,0)).difference(box(s1,-tc-c,400,0))
    g=g.difference(Polygon([(s0-1,-tc-c),(s0,-tc-c),(s0+.95*tc,0),(s0-1,0)]))
    g=g.simplify(.03)
    return g.difference(Point(*e).buffer(p['eye']/2)).difference(Point(p['s1']+p['front']*.6,2.2*p['s']+1.4).buffer(1.1)).difference(Point(p['hornx'],p['horny']).buffer(1.6)), e
def outline(p):
    L,W=p['L'],p['W']; w=W/2; t=W*p['tip']/2; r=p['rear']*L
    m,q=p['mid'][0]*L,p['mid'][1]*w       # a point on the side edge; .42 is a straight side, more is a leaf shape (then it rests on its belly when it lies on the side, nose in the air)
    return Polygon([(0,-w),(r,-w),(m,-q),(L,-t),(L,t),(m,q),(r,w),(0,w)])
def blade(p):
    tc=p['tc']; o=outline(p); slotw=p['ta']+2*p['clr']; slot=box(p['s0'],-slotw/2,p['s1'],slotw/2)
    ties=unary_union([Point(p['s1']+p['front']*.6,k*(slotw/2+p['rib']+2.2)).buffer(1.4) for k in (-1,1)])
    E=lambda poly,h,z0: trimesh.creation.extrude_polygon(poly,h).apply_translation([0,0,z0])
    st=box(3.3*p['s'],-p['strip']/2,.663*p['L'],p['strip']/2)
    # plate with a bevelled front edge: bed side full size and only `edge` thick, top side pulled in
    top=o.buffer(-p['bevel'],join_style=2).union(box(0,-p['W']/2,p['bevel']*1.5,p['W']/2)).intersection(o).convex_hull
    lo,hi=E(o,p['edge'],-tc),E(top,p['tp'],-tc); plate_=trimesh.convex.convex_hull(np.vstack([lo.vertices,hi.vertices]))
    plate_=trimesh.boolean.difference([plate_]+[E(q,40,-20) for q in [slot,*ties.geoms]],engine='manifold')
    parts=[plate_, E(st.difference(slot).difference(ties),tc,-tc)]
    for k in (-1,1):                                        # two ribs hold the arm upright and stiffen the blade
        y0=k*(slotw/2); y1=k*(slotw/2+p['rib'])
        prof=Polygon([(4*p['s'],-tc),(.95*p['L'],-tc),(.95*p['L'],-tc+p['tp']+1),(.60*p['L'],p['ribh']*.75),(p['s1'],p['ribh']),(p['s0'],p['ribh']*.6),(4*p['s'],0)])
        m=trimesh.creation.extrude_polygon(prof,p['rib']); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); m.apply_translation([0,max(y0,y1),0]); parts.append(m)
    for k in (-1,1):                                        # wing ribs, flat on the plate
        for (xa,xb_,zz) in ((26*p['s'],12*p['s'],.80),(80*p['s'],52*p['s'],.86)):
            zo=zz*p['W']/2*(1 if xb_<20*p['s'] else 1-(xb_/p['L']-p['rear'])*.88/.98); A=np.array([xa,k*(slotw/2+p['rib']*.5)]);B=np.array([xb_,k*zo]); L_=np.hypot(*(B-A)); h0=p['ribh']*.6
            m=trimesh.creation.extrude_polygon(Polygon([(0,-tc),(L_,-tc),(L_,-tc+p['tp']+.8),(0,h0*.6)]),p['rib']*.8)
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); m.apply_translation([0,p['rib']*.4,0])
            m.apply_transform(trimesh.transformations.rotation_matrix(np.arctan2(B[1]-A[1],B[0]-A[0]),[0,0,1])); m.apply_translation([A[0],A[1],0]); parts.append(m)
    m=trimesh.boolean.union(parts,engine='manifold')        # frame here: x, z sideways as second axis, y up
    return m
def arm(p):
    g,e=arm2d(p); return trimesh.creation.extrude_polygon(g,p['ta']),g,e
def assembled(p):
    b=blade(p); a,g,e=arm(p); a=a.copy(); a.apply_translation([0,0,-p['ta']/2]); a.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    return b,a,g,e
def poses(b,a,ballast=0,p=None):
    m=trimesh.util.concatenate([b,a]); m.density=RHO; vol=b.volume+a.volume
    n=np.array([.86*p['L'],2.,0.]) if p else np.zeros(3); com=((b.center_mass*b.volume+a.center_mass*a.volume)*RHO+n*ballast)/(vol*RHO+ballast)
    T,pr=trimesh.poses.compute_stable_poses(m,center_mass=com,sigma=0,threshold=.01); return m,T,pr
def stress(p,F=150.):
    g,e=arm2d(p); out={}; o=outline(p); A=o.area; tc=p['tc']
    # simulated worst lever of the line about the arm root: 54 mm; 20 deg off the arm gives 77 mm, so 1.4 times that
    M=F*p['Ls']*np.sin(np.radians(20)); out['arm root bending']=6*M/(p['ta']*p['hs']**2)
    lever=(p['s1']+p['front']*.5)-(p['s0']-p['toe']*.4); R=M/lever
    out['toe bending']=6*R*p['toe']*.5/(p['ta']*p['toeh']**2); out['toe pressing on blade']=R/(p['ta']*p['toe']*.8)
    N=F/np.sin(np.radians(35)); q=N/A                       # soil pressure on the blade, taken as even
    wing=o.intersection(box(-1,p['strip']/2,1e3,1e3)); Mw=q*wing.area*(wing.centroid.y-p['strip']/2); Lr=.75*p['L']
    out['blade wing, plate alone, average']=6*Mw/(Lr*p['tp']**2)
    hrib=p['ribh']*.3+tc-p['tp']; b2=2*p['rib']*.8; a1,a2=Lr*p['tp'],b2*hrib; yc=(a1*p['tp']/2+a2*(p['tp']+hrib/2))/(a1+a2)
    I=Lr*p['tp']**3/12+a1*(yc-p['tp']/2)**2+b2*hrib**3/12+a2*(p['tp']+hrib/2-yc)**2; out['blade wing with ribs, rib top']=Mw*(p['tp']+hrib-yc)/I
    xs=p['s1']+p['front']; f=o.intersection(box(xs,-1e3,1e3,1e3)); M2=q*f.area*(f.centroid.x-xs)
    # section: plate + strip + ribs at xs
    w=2*o.intersection(LineString([(xs,0),(xs,1e3)])).length; tc=p['tc']; hr=p['ribh']*.85
    S=[(w,-tc,-tc+p['tp']),(p['strip'],-tc+p['tp'],0),(2*p['rib'],0,hr)]
    ar=[b*(t-u) for b,u,t in S]; yc=sum(a_*(u+t)/2 for a_,(b,u,t) in zip(ar,S))/sum(ar)
    I=sum(b*(t-u)**3/12+a_*((u+t)/2-yc)**2 for a_,(b,u,t) in zip(ar,S)); out['blade spine bending']=M2*max(hr-yc,yc+tc)/I
    out['force between toes N']=R
    out['eye tear-out']=F/(2*p['ta']*(p['he']*.62-p['eye']/2)); return {k:round(float(v),1) for k,v in out.items()}
SIZES=dict(small=par(.625),middle=par(.8125),large=par(1.))
if __name__=='__main__':
    os.makedirs('stl',exist_ok=True); info={}
    for n,p in SIZES.items():
        b,a,g,e=assembled(p); mb,ma=b.volume*RHO,a.volume*RHO; ok=b.is_volume and a.is_volume; inter=trimesh.boolean.intersection([b,a],engine='manifold').volume if ok else -1
        nose=20*p['s']**3; m,T,pr=poses(b,a,nose,p); print(f"{n}: blade {mb:.0f} g + arm {ma:.0f} g = {mb+ma:.0f} g + nose weight {nose:.0f} g = {mb+ma+nose:.0f} g | watertight {b.is_watertight,a.is_watertight} pieces {b.body_count,a.body_count} overlap {inter:.2f} mm3 | area {outline(p).area/100:.0f} cm2 size {np.round(m.extents)}")
        for t,q in zip(T,pr):
            v=trimesh.transform_points(m.vertices,t); up=t[2,1]*0+t[:3,:3]@np.array([0,0,1.]); tipz=v[m.vertices[:,0]>p['L']*.995][:,2]
            tip=min(tr for tr,x in zip(v[:,2],m.vertices) if abs(x[0]-p['L'])<.6 and x[2]<1); d=t[:3,:3]@np.array([1.,0,0])
            print(f"   rests {q*100:3.0f} %: blade top looks {np.degrees(np.arcsin(up[2])):4.0f} deg up, tip {tip:4.0f} mm above ground, blade nose {np.degrees(np.arcsin(d[2])):4.0f} deg")
        print('   MPa at 150 N:',stress(p)); info[n]=dict(blade_g=mb,arm_g=ma,nose_g=nose,area_cm2=outline(p).area/100,**stress(p))
        bb=b.copy(); bb.apply_translation(-bb.bounds[0]); aa=trimesh.creation.extrude_polygon(af.rotate(g,min(range(-90,91),key=lambda k:max((lambda q:(q[2]-q[0],q[3]-q[1]))(af.rotate(g,k).bounds))),origin=(0,0)),p['ta']); aa.apply_translation(-aa.bounds[0])
        bb.export(f'stl/{n}_blade.stl'); aa.export(f'stl/{n}_arm.stl'); print('   arm on bed',np.round(aa.extents),'blade on bed',np.round(bb.extents))
    json.dump(info,open('stl/info.json','w'),indent=1)
