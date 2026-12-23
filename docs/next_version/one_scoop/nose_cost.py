"""What does each stronger front cost in hold? Dry sand, both drag sums.  python nose_cost.py"""
from smallest import *; from collections import OrderedDict
def var(s,name):
    p,g,M=geo(s); e=.0003
    if name=='keel 1.5 x': q=SC.par(s,keelx=1.5); p={**p,'m':SC.masses(q)[1]/1e3,'t':p['t']*1.4}
    if name=='keel 2 x': q=SC.par(s,keelx=2.); p={**p,'m':SC.masses(q)[1]/1e3,'t':p['t']*1.8}
    if name=='whole front edge 1.5 mm': e=.0015
    if name=='soft round nose, 10 mm wide, 3 mm thick': p={**p,'nose':.010,'round_nose':.003}
    if name=='spare tip, 14 mm wide, 6 mm thick joint': p={**p,'nose':.014,'round_nose':.006}
    return p,e
def J(x):
    sim,p,i,e=x; r=p.pop('round_nose',None); k=p['k']; q={a:v for a,v in {**p,'edge':e}.items() if a!='k'}
    if sim=='C':
        a=modC(**q)
        if r: a.edge(1,q['L']-q['back'],0,q['nose']*r,.02)         # the thick tip as a blunt face
        w=design.pull(a,soilC('dry sand',i),1.2,start=simC.on_ground(a),stop=150.); return w['T'][w['pull']>=.6].max()
    a=modA(**q); 
    if r: a.edge=max(a.edge,r*q['nose']/(a.wf*q['t']*2)*1.)
    w=simA.run(a,SOILA['dry sand'][i],1.2,.002,line0=3.5,start=.002); return w[300:,1].max()
if __name__=='__main__':
    with Pool(4) as pool:
        for s,need in ((.6,13.2),(.7,22.)):
            for n in ('as drawn','keel 1.5 x','keel 2 x','whole front edge 1.5 mm','soft round nose, 10 mm wide, 3 mm thick','spare tip, 14 mm wide, 6 mm thick joint'):
                p,e=var(s,n); c=np.array(pool.map(J,[('C',dict(p),i,e) for i in range(100)],chunksize=4)); a=np.array(pool.map(J,[('A',dict(p),i,e) for i in range(11)]))
                print(f'{s} {n:44s} {1e3*p["m"]+1e3*(p["eye_g"]+p["nose_g"]):4.0f} g | sum C {np.median(c):3.0f} N, enough {100*np.mean(c>=need):3.0f} % | sum A {np.median(a):3.0f} N, enough {100*np.mean(a>=need):3.0f} %',flush=True)
