"""How deep does a wheel dig that spins on the spot in dry sand, and what pulls it back out?   python3 dig.py
SUM 1, classic terramechanics (Bekker, Wong and Reece): pressure p = k (z/b)^n, weight = pressure and shear along the rim.
   Slip makes the sand softer: k(s) = k0 exp(-a s). Ribbed wheels a = 2.65, MEASURED fit of one laboratory (H, table 2.2).
   Smooth wheels a = 1.0, OWN fit to the measured points of another laboratory (I, figure 6).
   Bridge from slip to turns (OWN step): sand under a rolling wheel is rubbed over j = l s/(1-s), l = contact length.
   A wheel on the spot rubs j = 2 pi R N. Same j, same s.
SUM 2, geometry and energy: the rim throws out a layer of sand of thickness d (OWN fit: smooth 0.3 to 2 mm from I, ribbed or rough 2 to 13 mm from A and R); the sand slides back from both sides at its slope angle.
   Backing out = lifting the weight out of the pit along the pit's half length, plus rolling."""
import math, json, pathlib
PI=math.pi; PHI=math.radians(33)
def bis(f,a,b):
    fa=f(a)
    for _ in range(26):
        m=(a+b)/2
        if (f(m)>0)==(fa>0): a=m
        else: b=m
    return (a+b)/2
B0,N0=.15,1.23                                  # test wheel of the laboratory: width m, exponent
SURF='ribbed'; SOFT=dict(smooth=1.0,ribbed=2.65); LAYER=dict(smooth=(.0003,.0008,.002),ribbed=(.002,.006,.013))
def k_of(s,stiff,b): return stiff*2.35e5*math.exp(-SOFT[SURF]*s)*(b/B0)     # sand: pressure at one depth nearly the same for every width
def load(z,R,b,s,stiff):
    """weight that a wheel sunk to z carries: integral over the front rim, with shear"""
    tf=math.acos(max(-1,1-z/R)); n=40; W=0
    for i in range(n):
        t=tf*(i+.5)/n; tm=tf*.5; te=t if t>tm else tf-t      # pressure highest in the middle (Wong and Reece, simplified)
        p=k_of(s,stiff,b)*((R*(math.cos(te)-math.cos(tf)))/b)**N0
        W+=R*b*(p*math.cos(t)+p*math.tan(PHI)*min(1,s*3)*math.sin(t))*tf/n
    return W
def sink(W,R,b,s,stiff): return bis(lambda z:load(z,R,b,s,stiff)-W,1e-5,1.6*R) if load(1.6*R,R,b,s,stiff)>W else 1.6*R
def contact(z,R): return math.sqrt(max(1e-9,2*R*z-z*z)) if z<R else R
def dig1(W,R,b,N,stiff):
    """total sinkage after N turns on the spot"""
    j=2*PI*R*N; z=sink(W,R,b,0,stiff)
    for _ in range(18): l=contact(z,R); z=.5*z+.5*sink(W,R,b,j/(l+j),stiff)
    return z
def cap(z,R): return min(z,R+.0025)               # then the belly lies on the sand and carries
def resist1(W,R,b,z,z0,stiff):
    """HIGH side. Rolling = work to press the rut z0 (Bekker). Climbing = the steepest moment, wall as steep as loose sand can stand"""
    roll=b*k_of(0,stiff,b)*(z0/b)**N0*z0/(N0+1)/W
    dz=max(0,z-z0); c=max(0,1-dz/R); step=math.sqrt(max(0,1-c*c))/max(c,1e-9)
    return roll+min(math.tan(PHI),step)
def dig2(W,R,b,N,d,z0):
    thrown=2*PI*R*N*b*d
    def pit(dz):
        z=z0+dz; return dz*b*2*contact(z,R)+dz*dz/math.tan(PHI)*2*contact(z,R)*.5
    f=lambda dz:pit(dz)-thrown
    return z0+(bis(f,1e-7,1.4*R) if f(1.4*R)>0 else 1.4*R)
def resist2(W,R,dz,roll):   # LOW side: lifting work spread evenly over the way out
    return W*(dz/contact(max(dz,1e-6),R)+roll)
STIFF=(3.,1.5,.8); ROLL=(.05,.1,.2); TURNS=(0,.25,.5,1,2,5)
WHEELS={"cart 95 x 14":(.0475,.014),"wide 100 x 50":(.05,.05)}
def surf(x):
    global SURF; SURF=x
def table():
    out={}
    for name,(R,b) in WHEELS.items():
        for W in (5.,10.):
            rows=[]
            for N in TURNS:
                a=[cap(dig1(W,R,b,N,s),R) for s in STIFF]; z0=[dig1(W,R,b,0,s) for s in STIFF]
                g=[cap(dig2(W,R,b,N,d,z),R) if N else z for d,z in zip(LAYER[SURF],z0)]
                f1=[resist1(W,R,b,z,y,s) for z,y,s in zip(a,z0,STIFF)]
                f2=[resist2(W,R,z-y,r)/W for z,y,r in zip(g,z0,ROLL)]
                rows.append((N,a,g,f1,f2))
            out[name,W]=rows
    return out
def no_return(R,b,W,limit=.3,rollmax=.2):
    """turns until the pull passes limit x weight, for a rover that could still drive before (so its rolling share is at most rollmax)"""
    r={1:[],2:[]}
    for k in range(3):
        z0=dig1(W,R,b,0,STIFF[k])
        def F1(N): return min(rollmax,resist1(W,R,b,z0,z0,STIFF[k]))+resist1(W,R,b,cap(dig1(W,R,b,N,STIFF[k]),R),z0,STIFF[k])-resist1(W,R,b,z0,z0,STIFF[k])
        def F2(N): return resist2(W,R,cap(dig2(W,R,b,N,LAYER[SURF][k],z0),R)-z0,min(ROLL[k],rollmax))/W
        for w,F in ((1,F1),(2,F2)):
            a,c=1e-4,30.
            if F(a)>=limit: r[w].append(0.)
            elif F(c)<limit: r[w].append(99.)
            else: r[w].append(bis(lambda N:F(N)-limit,a,c))
    return r
def cart_pull(mass=2.,Ns=(0,.25,.5,1,2,5)):
    """2 kg cart: two wheels dug in, two only rolling. kg on the scale: sum 1 (stiff, best, soft), sum 2"""
    R,b=WHEELS["cart 95 x 14"]; W=mass*9.81/4; o=[]
    for N in Ns:
        f1,f2=[],[]
        for s,d,r in zip(STIFF,LAYER[SURF],ROLL):
            z0=dig1(W,R,b,0,s); a=resist1(W,R,b,z0,z0,s)
            z=cap(dig1(W,R,b,N,s),R) if N else z0; f1.append(2*W*(a+resist1(W,R,b,z,z0,s))/9.81)
            g=cap(dig2(W,R,b,N,d,z0),R)-z0 if N else 0; f2.append((2*W*r+2*resist2(W,R,g,r))/9.81)
        o.append((N,f1,f2))
    return o
def run():
    J={}
    for q in ("smooth","ribbed"):
        surf(q); t=table()
        for (n,W),rows in t.items():
            J[f"{q}|{n}|{W:.0f}"]=dict(rows=[dict(N=N,z1=a,z2=g,f1=f1,f2=f2) for N,a,g,f1,f2 in rows],nr=no_return(*WHEELS[n],W))
        J["cart2kg|"+q]=cart_pull()
    return J
if __name__=="__main__":
    print("CHECK of sum 1: calculated total sinkage in mm (stiff, best, soft) against MEASURED points read off figures")
    for q,n,W,R,b,pts in (("ribbed","H 320 x 150 mm, 66 N",66.2,.16,.15,((.05,8),(.5,22),(.8,44))),("ribbed","A 203 x 51 mm, sandpaper, 20 N, poppy seeds",20,.1016,.051,((0,18),(.5,27),(.7,33))),
        ("ribbed","M mini rover, 87 mm (width guessed 30), 3.4 N, buried",3.4,.0435,.03,((.98,35),)),("smooth","I 200 x 75 mm, 14.9 N",14.9,.1,.075,((.25,5.3),(.5,6.1),(.9,7.5))),("smooth","I 200 x 75 mm, 63.9 N",63.9,.1,.075,((.25,15.5),(.5,22.5),(.95,24.5)))):
        surf(q); print("  ",q,n,"|",*(f"slip {s}: measured {m}, calculated {[round(sink(W,R,b,s,k)*1e3) for k in STIFF]};" for s,m in pts))
    J=run(); r=lambda x,k=1:[round(v*k,2) for v in x]
    for key,v in J.items():
        if key.startswith("cart2kg"):
            print(key,"kg on the scale: turns, sum 1, sum 2"); [print("  ",N,r(a),r(g)) for N,a,g in v]; continue
        print(key,"N | turns, sinkage mm sum 1, sum 2, pull / weight sum 1, sum 2")
        for x in v["rows"]: print("  ",x["N"],r(x["z1"],1e3),r(x["z2"],1e3),r(x["f1"]),r(x["f2"]))
        print("   turns to the point of no return (0.3 x weight): sum 1",r(v["nr"][1]),"sum 2",r(v["nr"][2]))
    print("turns a second at 0.2 m/s, 95 mm wheel:",round(.2/(PI*.095),2))
    json.dump(J,open(pathlib.Path(__file__).with_name("dig.json"),"w"))
