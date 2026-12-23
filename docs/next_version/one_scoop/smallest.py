"""How small may the scoop be?  python smallest.py
Same drawing, scaled as a whole (scoop_cad.par(s)), dry sand only, both drag sums, edge 0.5 mm (printed) and 0.3 mm (filed). Edge does not scale: a nozzle stays a nozzle."""
from shape import *; import scoop_cad as SC, strength as ST
def geo(s):
    q=SC.par(s); _,g,M,_,_=SC.masses(q); k=s/.8125
    return dict(L=B['L']*k,W=B['W']*k,back=B['back']*k,Ls=B['Ls']*k,hs=B['hs']*k,ts=B['ts']*k,t=B['t']*k**.5,nose=.004,m=g/1e3,eye_g=q['eye_g']/1e3,nose_g=q['nose_g']/1e3,k=k),g,M
def C(p,S):
    p={a:v for a,v in p.items() if a!='k'}; a=modC(**p)
    return design.pull(a,S,1.2,start=simC.on_ground(a),stop=150.)
def job(x):
    sim,p,i,edge=x; p={**p,'edge':edge}; k=p['k']
    if sim=='C': r=C(p,soilC('dry sand',i)); T,w=r['T'],r['pull']
    else: r=simA.run(modA(**{a:v for a,v in p.items() if a!='k'}),SOILA['dry sand'][i],1.2,.002,line0=3.5,start=.002); T,w=r[:,1],r[:,0]
    return T[(w>.57)&(w<=.6)].mean(),T[w>=.6].max()
if __name__=='__main__':
    with Pool(4) as pool:
        for s in (.40,.47,.55,.60,.65,.70,.8125):
            p,g,M=geo(s); o=f's {s:.2f} blade {168*s:.0f} x {184*s:.0f} mm, printed {g:4.0f} g, with weights {M:4.0f} g |'
            for sim,n,e in (('C',60,.0005),('C',60,.0003),('A',11,.0005)):
                r=np.array(pool.map(job,[(sim,p,i,e) for i in range(n)],chunksize=3)); o+=f' sum {sim} edge {e*1e3:.1f}: 60 cm {np.median(r[:,0]):3.0f}, highest {np.median(r[:,1]):3.0f} ({np.percentile(r[:,1],10):.0f} to {np.percentile(r[:,1],90):.0f}), over 13 N {100*np.mean(r[:,1]>=13.2):3.0f} %, over 22 N {100*np.mean(r[:,1]>=22):3.0f} % |'
            print(o,flush=True)
        for s,F in ((.55,30),(.65,40),(.70,40)):
            ST.F_=F; R,_=ST.cases(SC.par(s),F); print(s,F,'N:',{c:round(float(25/max(v for z,v in q.items() if z!='N')),1) for c,q in R.items()})
