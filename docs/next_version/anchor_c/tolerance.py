"""How far can the real blade angle be from the drawn one, and which drawn angle is best in the worst case?  python tolerance.py"""
from compare import *
E_=2300.      # N/mm2, printed PLA, careful guess (data sheets 2300 to 3500)
def moves(p,T):
    """degrees: play in the hook, print error 0.2 mm on both contacts, bending at line force T (N)"""
    lever=(p['s1']+p['front']*.5)-(p['s0']-p['toe']*.4)                   # distance between the two contacts of the hook
    play=np.degrees(p['clr']/lever); err=np.degrees(.2*2/lever)
    a=ours(p); M=0.; soft=0.
    for s in ('dry sand, loose','dry sand, middle','dry sand, firm','dug bed'):
        r=pull(a,SOILS[s],1.2); ok=r['T']>10; q=r['stop'][ok]/r['T'][ok]; M=max(M,q.max(),key=abs) if len(q) else M; soft=min(soft,q.min()) if len(q) else soft
    x=np.linspace(0,p['Ls'],400); h=p['hs']+(p['he']-p['hs'])*x/p['Ls']; I=p['ta']*h**3/12
    lev=max(abs(M),abs(soft))*1000; P=T*lev/p['Ls']                      # force square to the arm at its end
    end=np.trapezoid(P*(p['Ls']-x)**2/(E_*I),x); arm_=np.degrees(end/p['Ls'])
    tc=p['tc']; hr=p['ribh']*.8; b=[(p['strip'],-tc,0),(2*p['rib'],0,hr)]; ar=[w*(t-u) for w,u,t in b]; yc=sum(A*(u+t)/2 for A,(w,u,t) in zip(ar,b))/sum(ar)
    Ib=sum(w*(t-u)**3/12+A*((u+t)/2-yc)**2 for A,(w,u,t) in zip(ar,b)); blade_=np.degrees(T*lev*.35*p['L']/2/(E_*Ib))
    return play,err,arm_,blade_,(M,soft)
def cell(x):
    who,ang,edge,nm,k=x; a=ours({**SIZES[who],'ang':ang},edge=edge); S,_=draw(nm,k,1.); r=pull(a,S,1.2,stop=160.); T=np.minimum(r['T'],160.); return T[r['pull']>=.6].max()
if __name__=='__main__':
    for n,p in SIZES.items():
        for T in (50,100): q=moves(p,T); print(f"{n:7s} {T:3d} N: play {q[0]:.2f}  print error +-{q[1]:.2f}  arm bends {q[2]:.2f}  blade bends {q[3]:.2f} deg   moment per newton {q[4][0]*1e3:.0f} / {q[4][1]*1e3:.0f} mm")
    A=(20,22,24,26,27,28,30,32,34); N=16
    for who in ('middle','large'):
        for edge in (.0005,.0008):
            with Pool(4) as pl: r=np.array(pl.map(cell,[(who,a,edge,s,k) for a in A for s in ('dry sand','damp sand','dug bed') for k in range(N)],chunksize=8)).reshape(len(A),3,N)
            print(f'\n{who}, front edge {edge*1e3} mm. Highest pull 60 to 120 cm, N: dry sand weakest / middle, then share that bites')
            for a,q in zip(A,r): print(f"  true angle {a}: {q[0].min():4.0f} /{np.median(q[0]):4.0f}    dry {100*np.mean(q[0]>15):3.0f} %  damp {100*np.mean(q[1]>15):3.0f} %  dug bed {100*np.mean(q[2]>15):3.0f} %")
