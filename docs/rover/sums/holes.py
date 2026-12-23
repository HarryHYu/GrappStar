import json, numpy as np, trimesh, os
from model import *
from shapely.geometry import Polygon
out={}
for n in ("frame_deck_1","frame_deck_2"):
    v,f=posed(n); t=trimesh.Trimesh(v,f,process=True)
    s=t.section(plane_origin=[0,0,-169],plane_normal=[0,0,1]).to_2D(to_2D=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,169],[0,0,0,1.]]))[0]
    hs=[]
    for p in s.polygons_full:
        for r in p.interiors:
            q=Polygon(r); c=q.centroid; d=2*np.sqrt(q.area/np.pi); hs.append((round(c.x,1),round(c.y,1),round(d,2)))
    out[n]=dict(holes=hs, outer=[list(map(list,np.round(p.exterior.coords,1))) for p in s.polygons_full])
    print(n,hs)
json.dump(out,open('holes.json','w'))
