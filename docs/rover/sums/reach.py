"""Can a screwdriver reach the rover holes from above on the finished machine? Rays straight up in a 7 mm circle; height of the first thing in the way."""
import numpy as np, json
from model import *
from fix import B
th=np.linspace(0,2*np.pi,13)[:-1]; ring=np.vstack([[0,0]]+[[r*np.cos(a),r*np.sin(a)] for r in (1.7,3.5) for a in th])
T=[(n,)+posed(n) for n in J["rows"] if not n.startswith(("frame_deck","launch_line","launch_dart"))]
out={}
for h in B:
    P=ring+np.array(h); first={}
    for n,v,f in T:
        if v[:,0].min()>h[0]+4 or v[:,0].max()<h[0]-4 or v[:,1].min()>h[1]+4 or v[:,1].max()<h[1]-4: continue
        t=v[f]; a,b,c=t[:,0],t[:,1],t[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); ok=np.abs(d)>1e-9; a,b,c,d=a[ok],b[ok],c[ok],d[ok]
        for p in P:
            u=((p[0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(p[1]-a[:,1]))/d; w=((b[:,0]-a[:,0])*(p[1]-a[:,1])-(p[0]-a[:,0])*(b[:,1]-a[:,1]))/d
            m=(u>=0)&(w>=0)&(u+w<=1)
            if m.any(): z=(a[m,2]+u[m]*(b[m,2]-a[m,2])+w[m]*(c[m,2]-a[m,2])).min()-DECK_TOP; first[n]=min(first.get(n,1e9),z)
    s=sorted(first.items(),key=lambda q:q[1])[:3]; out[str(h)]=[(n,round(float(z))) for n,z in s]; print(h,"first in the way (mm over the deck):",out[str(h)] or "nothing")
json.dump(out,open("reach.json","w"),indent=1)
