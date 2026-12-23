"""Puts blade and arm of each size on one 256 x 256 mm plate (3 mm rim) and writes one STL per size."""
from cad import *
def plate(n,p):
    b,a,g,e=assembled(p); o=outline(p); best=None
    for rb in (0,90,180,270):
        B=af.rotate(o,rb,origin=(0,0)); B=af.translate(B,3-B.bounds[0],3-B.bounds[1]); Bb=B.buffer(4)
        for ra in range(0,360,5):
            G=af.rotate(g,ra,origin=(0,0)); x0,y0,x1,y1=G.bounds
            for x in np.arange(3,253-(x1-x0),6):
                for y in np.arange(3,253-(y1-y0),6):
                    if not af.translate(G,x-x0,y-y0).intersects(Bb): return b,a,g,rb,ra,x-x0,y-y0,B
    return None
if __name__=='__main__':
    R=trimesh.transformations.rotation_matrix
    for n,p in SIZES.items():
        q=plate(n,p)
        if q is None: print(n,'does not fit on one plate'); continue
        b,a,g,rb,ra,x,y,B=q
        m=b.copy(); m.apply_transform(R(np.radians(rb),[0,0,1])); m.apply_translation([3-m.bounds[0][0],3-m.bounds[0][1],-m.bounds[0][2]])
        k=trimesh.creation.extrude_polygon(af.translate(af.rotate(g,ra,origin=(0,0)),x,y),p['ta'])
        c=trimesh.util.concatenate([m,k]); c.export(f'stl/{n}_one_plate.stl')
        print(n,'plate ok',np.round(c.bounds).tolist(),'touch',trimesh.boolean.intersection([m,k],engine='manifold').volume)
