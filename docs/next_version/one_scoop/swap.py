"""Both anchors and the rival plough in both drag simulations. Same dry sand (15.5 kN/m3), same start (standing on nose and line end, nose 2 mm deep), same line (1 mm, 3.5 degrees up).
python swap.py        python swap.py why   takes the difference apart, one step at a time"""
import sys, os, importlib.util, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); C=H+'/../anchor_c'; A=H+'/../anchor_a/sums'
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
simA=load('simA',A+'/dragsim.py'); sys.path.insert(0,C); import dragsim as simC, design, cad      # cad = drawing of anchor C
FIT=[(2,4,20),(2,5,16),(2.5,3,25),(2.5,4,20),(3,3,30),(3,3,35),(3,4,25),(3,5,20),(3.5,4,35),(4,3,25),(4,4,30)]        # team A's 11 dry sands
SA=[simA.Soil('dry',15.5e3,0,33,22,*n) for n in FIT]; SC=[simC.soil(p,15.5e3) for p in (31,32,33,34,35,36,37,38,39,40)]
# the wide head of team A: blade 144 x 135 mm mean (220 at the root, 30 at the nose), arm 228 mm, 37 degrees, 148 g (masses_anchor.json, from_cad.py)
def wideA(**k): return simA.Anchor(**{**dict(name='wide head',Lf=.144,wf=.1347,tf=.0022,Ls=.228,hs=.012,ts=.005,beta=37,m=.122,xg=.27,aft=.083,line=1e-3,taper=30/220,edge=.08,mt=.026),**k})
def wideC(edge=.0005,ang=37,Ls=.228):
    prof=lambda f:float(np.interp(f,[0,.248,.875,.958,1],[.220,.220,.030,.010,.002])); c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    a=simC.Anchor((Ls*c,Ls*s),0,.049,.12*c,.099,.05,fixed=True,line_d=.001); a.plate(1,-.012,.132,0,prof,.0022,n=20,wref=.2)
    for k in range(12): u,v=k/12,(k+1)/12; a.edge(1,-.012+.144*(u+v)/2,0,(prof(u)-prof(v))*edge,.02)
    a.bar(0,(0,0),a.eye,.012,.005); a.bar(0,(-.004,.0),(-.004,.1),.004,.005,count=2); a.ang=ang; return a
P=cad.SIZES['large']
def scoopA(**k): return simA.Anchor(**{**dict(name='light scoop',Lf=.168,wf=.0145/.168,tf=.0023,Ls=.225,hs=.018,ts=.0045,beta=25,m=.101,xg=.3,aft=40/168,line=1e-3,taper=.06,edge=.08,mt=.020),**k})
def scoopC(**k): return design.ours(P,**k)
def rivalA(**k): return simA.Anchor(**{**dict(name='rival',Lf=.11,wf=.10,tf=.004,Ls=.30,hs=.0064,ts=.0064,beta=22,m=.25,xg=.2,aft=0,line=.5e-3,taper=.3,edge=.5),**k})
def A_(a,way=1.2,S=SA,**k):
    r=[simA.run(a,s,way,.002,line0=3.5,start=.002,**k) for s in S]; return np.array([[q[int(.6/.002)-15:int(.6/.002),1].mean(),q[int(.6/.002):,1].max(),1e3*q[int(.6/.002),2],np.mean(q[:,7]>.05)] for q in r])
def C_(a,way=1.2,S=SC,st=None):
    o=[]
    for s in S:
        r=design.pull(a,s,way,start=st or simC.on_ground(a)); o.append([design.hold(r,.6),r['T'][r['pull']>=.6].max(),design.tipdepth(a,r)[399],r['bad']/len(r['T'])])
    return np.array(o)
def txt(r): return '%4.0f (%.0f to %.0f)'%tuple(np.percentile(r[:,0],(50,10,90)))+' | peak %4.0f (%.0f to %.0f)'%tuple(np.percentile(r[:,1],(50,10,90)))+' | nose %3.0f mm | skates %2.0f %% | unsolved %.0f %%'%(np.median(r[:,2]),100*np.mean(r[:,1]<15),100*r[:,3].mean())
if __name__=='__main__':
    print('N in dry sand: after 60 cm, highest from 60 to 120 cm. Middle and 10 to 90 % of the sands')
    for n,a,c in (('light scoop (C)',scoopA(),scoopC()),('wide head (A)',wideA(),wideC()),('rival, 75 measured',rivalA(),design.rival())): print(f'{n:20s} in sum A',txt(A_(a))); print(f"{'':20s} in sum C",txt(C_(c)))
    if 'why' in sys.argv:
        print('\nLight scoop in sum A, changed one by one:')
        for n,k in (('as drawn',{}),('no nose weight',dict(mt=.001)),('blade 30 deg',dict(beta=30)),('37 deg',dict(beta=37)),('hinge at the rear like A',dict(aft=.083)),('arm 12 mm high like A',dict(hs=.012)),('shape like A (same area)',dict(taper=.136))): print(f'  {n:28s}',txt(A_(scoopA(**k))))
        print('Wide head in sum C:')
        for n,k in (('as drawn, edge 0.5',{}),('edge 1.5',dict(edge=.0015)),('30 deg',dict(ang=30)),('25 deg',dict(ang=25))): print(f'  {n:28s}',txt(C_(wideC(**k))))
