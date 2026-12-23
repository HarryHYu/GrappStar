# can the arm be hooked into the blade? search a collision-free path in the plane

from cad import *
from collections import deque
for n,p in SIZES.items():
    g,e=arm2d(p);tc=p['tc'];w=unary_union([box(0,-tc,p['s0'],0),box(p['s1'],-tc,p['L'],0)]).buffer(-.05)
    st=1.;sn={};q=deque([(0,0,0)]);sn[(0,0,0)]=None;done=None
    c=(p['s0'],0)
    def ok(k): return not af.translate(af.rotate(g,k[2]*3,origin=c),k[0]*st,k[1]*st).intersects(w)
    print(n,'seated ok',ok((0,0,0)),end=' ')
    while q:
        k=q.popleft()
        if af.translate(af.rotate(g,k[2]*3,origin=c),k[0]*st,k[1]*st).bounds[1]>0: done=k;break
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            m=tuple(a+b for a,b in zip(k,d))
            if m in sn or abs(m[0])>40 or not -20<=m[1]<=40 or abs(m[2])>40: continue
            if ok(m): sn[m]=k;q.append(m)
    print('path out:',done,'states',len(sn))
