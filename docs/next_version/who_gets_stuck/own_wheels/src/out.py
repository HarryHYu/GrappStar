"""Way out with the own wheels: push that a manoeuvre can give against the pull that the pit needs, both as a share of the weight.
Uses the two models of ../../point_of_no_return/src/dig.py.   python3 out.py > out.txt
NEED at a sinkage z.  Sum 1: the hardest moment, wall of the pit as steep as loose sand stands (HIGH side).  Sum 2: lifting work spread over the way (LOW side).
PUSH: rolling wheels 0.26 of the weight on them (0.20 to 0.35; MEASURED 0.25 and 0.27 for a 400 kg rover on test soil, our range)."""
import sys,math,json,pathlib,functools
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/"point_of_no_return"/"src")); sys.dont_write_bytecode=True
import dig
G=9.81; PUSH=(.20,.26,.35); LOCK=(.84,.9,.97); MU=math.tan(math.radians(33)); RHO=1550
R,B=dig.WHEELS["cart 95 x 14"]
@functools.lru_cache(None)
def z0(W,k): return dig.dig1(W,R,B,0,dig.STIFF[k])
def need(W,z,k,longer=0.):
    """share of the load, sum 1 and sum 2, for one wheel sunk to z. longer: metres of way won by gentle swings"""
    a=min(z0(W,k),z); dz=max(0,z-a); s=dig.STIFF[k]
    r1=min(.2,dig.resist1(W,R,B,a,a,s)); c=1-dz/R; step=math.sqrt(max(0,1-c*c))/max(c,1e-9)
    if longer: step=min(step,dz/longer if dz else 0)
    l=dig.contact(max(dz,1e-6),R)
    return r1+min(MU,step), dig.ROLL[k]+dz/(l+longer)
def side(W,z,k):
    """wheel pushed sideways: wall of sand as long as the sunk part of the wheel, plus rubbing (both sums the same)"""
    kp=math.tan(math.pi/4+math.radians(33)/2)**2; L=2*dig.contact(z,R)
    return (.5*RHO*G*z*z*kp*(L+.7*z)*(.6,1,1.5)[k])/W+(.4,.5,MU)[k]
def rover(m,wheels,z,deep=2,share=None,k=1,longer=0.,sideways=False):
    """share of the whole weight needed when `deep` wheels are sunk to z, the others only as deep as they must"""
    f=deep/wheels if share is None else share; Wd=m*G*f/deep; Wo=m*G*(1-f)/(wheels-deep) if wheels>deep else 0
    if sideways: d=side(Wd,z,k); o=side(Wo,z0(Wo,k),k) if Wo else 0; return d*f+o*(1-f),d*f+o*(1-f)
    d=need(Wd,z,k,longer); o=need(Wo,z0(Wo,k),k) if Wo else (0,0)
    return tuple(d[i]*f+o[i]*(1-f) for i in (0,1))
def tri(fn): v=[fn(k) for k in range(3)]; return [[v[k][i] for k in range(3)] for i in (0,1)]
def s(v,q=1,d=2): return f"{v[1]*q:.{d}f} ({min(v)*q:.{d}f} to {max(v)*q:.{d}f})"
out={}
if __name__=="__main__":
    print("A. straight back. Pull needed / whole weight, by depth of the sunk wheels (axle height = 47.5 mm). Push of all wheels: 0.26 (0.20 to 0.35)")
    for m in (2,3.5,5):
        for w,dp in ((4,4),(4,2),(6,6),(6,2)):
            for h in (.25,.5,.75,1.):
                z=h*R; a=tri(lambda k:rover(m,w,z,dp,k=k)); out[f"{m}|{w}|{dp}|{h}"]=a
                print(f"  {m} kg, {w} wheels, {dp} sunk to {z*1e3:.0f} mm: sum 1 {s(a[0])}, sum 2 {s(a[1])}")
    print("own depth of a wheel at rest, mm (stiff, best, soft):",{f"{m} kg {w} wheels":[round(z0(m*G/w,k)*1e3) for k in range(3)] for m in (2,3.5,5) for w in (4,6)})
    print("B. weight moved: 2 of 4 wheels sunk, they carry 50, 30, 20 % ")
    for m in (2,3.5,5):
        for sh in (.5,.3,.2): a=tri(lambda k:rover(m,4,.6*R,2,share=sh,k=k)); print(f"  {m} kg, {sh:.0%}: sum 1 {s(a[0])}, sum 2 {s(a[1])}"); out[f"tip|{m}|{sh}"]=a
    print("C. sideways, 4 wheels at 0.6 axle height"); 
    for m in (2,3.5,5): a=tri(lambda k:rover(m,4,.6*R,4,k=k,sideways=True)); print("  ",m,s(a[0])); out[f"side|{m}"]=a
    print("D. gentle swings of 3 cm, 4 wheels at 0.6 axle height")
    for m in (2,3.5,5):
        for lo in (0,.03): a=tri(lambda k:rover(m,4,.6*R,4,k=k,longer=lo)); print("  ",m,lo,s(a[0]),s(a[1])); out[f"swing|{m}|{lo}"]=a
    print("   height that a run-up gives, mm:",{v:round(v*v/2/G*1e3,1) for v in (.05,.2,.5,1,5)})
    print("E. one wheel turns, three stand still (stiff frame): push",[round(p/4,2) for p in PUSH],"against",[round(l*.75,2) for l in LOCK])
    print("F. push-pull with a wheelbase that changes: 4 wheels, 2 hold, 2 are moved. hold",[round(l*.5,2) for l in LOCK],"measured for a whole 400 kg rover 0.33 to 0.37")
    print("G. turning on the spot, square track: each wheel slides sideways about 0.7 of its way: need about 0.7 x sideways",{m:round(.7*out[f'side|{m}'][0][1],2) for m in (2,3.5,5)})
    M=2.; z=.0275; c={}
    c["straight"]=tri(lambda k:rover(M,4,z,2,k=k)); c["weight"]=tri(lambda k:rover(M,4,z,2,share=.3,k=k)); c["swing"]=tri(lambda k:rover(M,4,z,2,k=k,longer=.03)); c["side"]=tri(lambda k:rover(M,4,z,2,k=k,sideways=True))
    print("TEST 2 kg cart, two wheels pressed in to 27.5 mm (axle 20 mm above the sand), kg on the scale")
    for n,a in c.items(): print("  ",n,"sum 1",s(a[0],M,1),"sum 2",s(a[1],M,1)); out["test|"+n]=a
    json.dump(out,open(H/"out.json","w"))
def deepest(m,wheels,deep,which,push,k):
    """extra sinkage in mm, below the wheel's own rut, up to which straight back works"""
    W=m*G/wheels; a=z0(W,k); best=0
    for i in range(0,400):
        if rover(m,wheels,a+i*1e-4,deep,k=k)[which]<=push: best=i*.1
        else: break
    return best
if __name__=="__main__":
    print("Straight back works up to this extra depth, mm (weak wheels and stiff sand / best / strong wheels), sum 2 | sum 1")
    for m in (2,3.5,5):
        for w,dp in ((4,4),(4,2),(6,6),(6,2)):
            print(f"  {m} kg, {w} wheels, {dp} dug in:",[round(deepest(m,w,dp,1,p,k),1) for p,k in ((.2,1),(.26,1),(.35,1),(.35,0),(.2,2))],[round(deepest(m,w,dp,0,p,1),1) for p in (.2,.26,.35)])
