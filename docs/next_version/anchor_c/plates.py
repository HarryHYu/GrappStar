"""Blade and arm of each size on one 256 x 256 plate, as small a block as possible, in the middle.
Writes stl/<size>_one_plate.stl and shapes for the slicer.   python plates.py
python plates.py slice    also makes <size>_plate_PLA.3mf with all settings and slices it with the real Bambu Studio (BAMBU_STUDIO must be set, see base/tools/ready_to_print.py)"""
import sys, shutil, tempfile
from cad import *
from multiprocessing import Pool
R=trimesh.transformations.rotation_matrix
def pack(x):
    n,ra,gap=x; p=SIZES[n]; g,_=arm2d(p); o=outline(p).buffer(gap); G=af.rotate(g,ra,origin=(0,0)); best=(1e9,)
    for rb in range(0,360,15):
        B=af.rotate(o,rb,origin=(0,0)); bx=B.bounds; ax=G.bounds
        for dx in np.arange(bx[0]-ax[2],bx[2]-ax[0]+1,8):
            for dy in np.arange(bx[1]-ax[3],bx[3]-ax[1]+1,8):
                u=(min(bx[0]+gap,ax[0]+dx),min(bx[1]+gap,ax[1]+dy),max(bx[2]-gap,ax[2]+dx),max(bx[3]-gap,ax[3]+dy)); s=max(u[2]-u[0],u[3]-u[1])
                if s<best[0] and not af.translate(G,dx,dy).intersects(B): best=(s,rb,ra,dx,dy,u)
    return best
def plate(n,pool,gap):
    q=min(pool.map(pack,[(n,a,gap) for a in range(0,360,15)]),key=lambda b:b[0]); s,rb,ra,dx,dy,u=q; p=SIZES[n]; b,a,g,e=assembled(p)
    m=b.copy(); m.apply_transform(R(np.radians(rb),[0,0,1])); m.apply_translation([0,0,-m.bounds[0][2]])
    k=trimesh.creation.extrude_polygon(af.translate(af.rotate(g,ra,origin=(0,0)),dx,dy),p['ta'])
    c=[128-(u[0]+u[2])/2,128-(u[1]+u[3])/2,0]; m.apply_translation(c); k.apply_translation(c); return s,m,k
if __name__=='__main__':
    P={}
    with Pool(4) as pool:
        for n in SIZES:
            s,m,k=plate(n,pool,12.); t=trimesh.util.concatenate([m,k]); t.export(f'stl/{n}_one_plate.stl'); P[n]=(m,k)
            print(n,'block',np.round(t.extents,1),'free rim mm %.0f'%((256-max(t.extents[:2]))/2),'touch',trimesh.boolean.intersection([m,k],engine='manifold').volume)
    if 'slice' in sys.argv:
        root=os.path.abspath('../../..'); sys.path.insert(0,root+'/base'); from tools import ready_to_print as T; out='docs/next_version/anchor_c'; res={}
        with tempfile.TemporaryDirectory(dir=root) as d:
            for n,(m,k) in P.items():
                brim=5. if (256-max(trimesh.util.concatenate([m,k]).extents[:2]))/2>8 else None
                f=f'{d}/{n}_plate_PLA.3mf'; T.write(f,[(f'{n}_blade',m.vertices,m.faces),(f'{n}_arm',k.vertices,k.faces)],None)
                import zipfile
                with zipfile.ZipFile(f,'a') as z: z.writestr('Metadata/model_settings.config','<config>'+''.join(f'<object id="{2*q+2}"><metadata key="name" value="{n}_{w}"/></object>' for q,w in enumerate(('blade','arm')))+'</config>')      # so that the names stay
                j=T.Job(os.path.relpath(f,root),'PLA',brim='plate' if brim else None,brim_mm=5.,walls=4,infill=100,out=out); T.make(j); r=T.check(j,pictures='img/slicer'); res[n]=r
                print(n,{q:r.get(q) for q in ('time_h','grams','printed_box','brim','supports','warnings','bad','program')})
        json.dump(res,open('slicer.json','w'),indent=1)
