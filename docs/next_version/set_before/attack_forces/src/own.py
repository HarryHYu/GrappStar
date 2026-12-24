"""Attack on the machine that sets a screw before the crossing. OWN sums, written before opening its MACHINE.md, sums.py/.txt, holds.py/.txt, check.py.
Known at that time: parts.py, kit.py (sizes), two pictures, the motor numbers of the order, and ONE line of holds.py seen by accident (its feed formula, the usual screw formula).
python3 own.py > own.txt      N, mm, N m. Ranges: low / best / high"""
import math, random
G=9.81; rad=math.radians
def q(v,p): v=sorted(v); return v[int(p*(len(v)-1))]
U=lambda a,b:random.uniform(a,b); T=lambda a,m,b:random.triangular(a,b,m)
random.seed(1)
# ---- 1 lifting of the rear wheels. x forward from the rear axle. Spindle a behind the axle. Pivot = front wheels
ROV={2:.17,3:.25,5:.30}                       # kg: distance of first to last axle, m (2 kg: 252 mm long with 80 mm wheels; 2.7 kg chassis 420 mm long with 120 mm wheels; others guessed)
def lift(m,slope,L,a,c=.5,h=.07,mach=.33,hm=.2):
    """push at which the rear wheels leave the ground. c = middle of mass, share of L in front of the rear axle. slope > 0: nose uphill"""
    s=rad(slope); M=lambda w,x,z: w*G*((L-x)*math.cos(s)+z*math.sin(s))       # nose uphill: weight acts further back
    return (M(m,c*L,h)+M(mach,-a,hm))/(L+a)
print("1. PUSH THAT LIFTS THE REAR WHEELS, N (middle of mass in the middle of the axles 0.5; 0.4 = further back; 0.6 = further front). Machine 0.33 kg extra, 60 mm behind the rear axle")
for m,L in ROV.items():
    for sl in (-15,-10,0,10,15): print(f"   {m} kg axles {L*1e3:.0f} mm, nose {'up' if sl>0 else 'down' if sl<0 else 'level'} {abs(sl):2d}: best {lift(m,sl,L,.06):.0f}  (0.6: {lift(m,sl,L,.08,.6):.0f}, 0.4: {lift(m,sl,L,.05,.4):.0f})")
# ---- 2 ground: qc cone resistance at 100 mm MPa (GUESSED classes), power of its growth with depth, fs/qc rubbing, c cohesion kPa, phi
SOIL={"loose dry sand":((.1,.2,.4),1.,(.006,.01,.02),(0,0,.3),(30,33,36)),"dug garden bed":((.1,.25,.5),.7,(.01,.02,.04),(1,3,6),(25,30,34)),"settled moist garden soil":((.4,.8,1.5),.4,(.015,.03,.05),(5,12,25),(24,28,33)),
 "firm lawn":((.8,1.5,2.5),.25,(.015,.03,.05),(12,25,50),(22,27,32)),"dry hard ground":((2,3.5,6),.15,(.01,.02,.04),(30,60,120),(28,33,38))}
def core(s): return .7+(2.1-.7)*min(1,s/16) if s<16 else 2.1+2.1*min(1,(s-16)/52)     # long point, mm
def thr(s): c=core(s); return c+(5.75-c)*min(1,max(0,(s-6)/40))
FLATCUT=.94
def drive(qc,n,fr,c,phi,rot,grip,mu=.4):
    """push from outside (N) and torque at the ground (N m) at every depth z. Thread helps with at most the soil cylinder it holds, times grip"""
    P=[];Tq=[]
    for z in range(4,101,4):
        tip=side=th=t=0.
        for i in range(0,z,2):
            s=i+1; d=z-s; k=(max(d,2)/100)**n; r=core(s); R=thr(s); dA=math.pi*(core(i+2)**2-core(i)**2)*FLATCUT
            fN=qc*k*dA*rot; tip+=fN; t+=fN*mu*r*1e-3*1.0
            f=fr*qc*k*2*math.pi*r*2; lead=8/math.hypot(8,2*math.pi*r); side+=f*lead; t+=f*math.sqrt(1-lead**2)*r*1e-3
            if R-r>.3: t+=2*fr*qc*k*math.pi*(R*R-r*r)/8*2*.6*(R+r)/2*1e-3*1.3      # rubbing on the faces of the thread
            sv=16e-3*d*1e-3; tau=(c*1e-3+1.5*sv*math.tan(rad(phi)))                 # MPa: cohesion + sideways pressure of the soil
            if R-r>.8: th+=tau*2*math.pi*R*2
        pull=min(tip+side,grip*th); P.append(tip+side-pull); Tq.append(t+pull*8e-3/(2*math.pi)*1.6)
    return max(P),max(Tq),P,Tq
print("\n2. PUSH AND TORQUE TO REACH 100 mm (middle; 10 to 90 of 100 draws). Soil classes are guesses, no measurement of ours")
RES={}
for n,(Q,e,fr,c,ph) in SOIL.items():
    d=[]
    for _ in range(1500):
        x=T(Q[0],Q[2],Q[1]) if False else random.triangular(Q[0],Q[2],Q[1]); p=drive(x,e,random.triangular(fr[0],fr[2],fr[1]),random.triangular(c[0],c[2],c[1]),random.triangular(ph[0],ph[2],ph[1]),U(.5,.9),U(.3,1.)); d.append(p[:2])
    RES[n]=d; print(f"   {n:26s} push {q([a for a,_ in d],.5):5.1f} ({q([a for a,_ in d],.1):.1f} to {q([a for a,_ in d],.9):.1f}) N   torque at the ground {q([b for _,b in d],.5):.3f} ({q([b for _,b in d],.1):.3f} to {q([b for _,b in d],.9):.3f}) N m")
# ---- 3 motor
def nut(Qx,mu,r=11.45e-3): return Qx*r*math.tan(math.atan(8/(2*math.pi*11.45))+math.atan(mu/math.cos(rad(45))))
print("\n3. MOTOR 0.13 working, 0.36 N m stalled")
for mu in (.2,.3,.45): print(f"   nut, friction {mu}: "+", ".join(f"{Q} N push eats {nut(Q,mu):.3f}" for Q in (5,10,15,20,30))+f"; push at which nothing of 0.13 is left {.13/nut(1,mu):.0f} N, of 0.36 {.36/nut(1,mu):.0f} N; efficiency {100*8e-3/(2*math.pi)/nut(1,mu):.0f} %")
lim={m:lift(m,0,L,.06) for m,L in ROV.items()}
print("   reaches 100 mm, of 100 draws (rear wheels stay down AND torque enough):")
for n,d in RES.items():
    o=[]
    for m in ROV:
        for mot in (.13,.36*.8):
            ok=0
            for P,t in d:
                L=lift(m,0,ROV[m],U(.04,.08),U(.4,.6)); ok+= P<L and t+nut(P,U(.2,.45))+.006<mot
            o.append(f"{m} kg at {mot:.2f}: {100*ok/len(d):.0f}")
    b=sum(t+nut(P,.3)+.006>=.13 for P,t in d)/len(d); a=sum(P>=lim[3] for P,_ in d)/len(d); print(f"   {n:26s}",", ".join(o),f"| 3 kg stops because: lifts {100*a:.0f}, motor 0.13 too weak {100*b:.0f}")
def roller(T0,wrap,mu=.3,axle=1.5,r=6.5): return T0*(1-2*math.sin(rad(wrap)/2)*mu*axle/r)
def haul(tq,rl,mu=.3): F=tq/((rl+mu*3.6*1.2)*1e-3); return roller(roller(F,90,mu),65,mu)
print("   winding: pull after drum journal and two rollers (friction 0.3)"); 
for rl in (6.1,9,12): print(f"     radius of the line on the drum {rl} mm: {haul(.13,rl):.0f} N working, {haul(.36,rl):.0f} N stalled, line speed {2*math.pi*rl*64/60:.0f} mm/s at 64 turns a minute")
tot=0; r=5.6; w=24-2.3-6.6-2; k=0
while tot<5000: r1=r+.5; tot+=w/1.05*2*math.pi*r1; r+=.87; k+=1
print(f"   5 m of 1 mm line: {k} layers on {w:.0f} mm width, outer radius {r:.1f} mm; flange 12.2 mm. Holds {sum((w/1.05)*2*math.pi*(5.6+.5+.87*i) for i in range(int((12.2-5.6)/.87)))/1000:.1f} m laid perfectly")
R=12/.35; I=lambda t:.033+t/.36*.317
for t in (.13,.36): 
    n=100*(1-t/.36); mech=t*n*2*math.pi/60; heat=12*I(t)-mech; print(f"   heat at {t} N m: {I(t)*1e3:.0f} mA, {n:.0f} turns a minute, {heat:.1f} W lost, warms 10 g of metal by {heat/4.2:.2f} degrees a second; 14 turns take {14/n*60 if n else 0:.0f} s")
# ---- 4 letting go
print("\n4. SLOT. Way out 14 mm. Play: neck 0.25 mm each side, T 0.3 each side, 0.6 in height")
def slide(axial,twist,mu,sand,alpha): 
    N=axial+2*twist/7.4e-3; a=rad(alpha); d=math.cos(a)-mu*math.sin(a); return (mu*N+sand)/d if d>.05 else 999
for nm,ax,tw,sa in (("clean, unloaded",1,0,0),("screw still pressed with 8 N",8,0,0),("same, motor still holds 0.03 N m twist",8,.03,0),("same, motor holds 0.13",8,.13,0),("same as line 3, sand wedged 10 N",8,.03,10)):
    print(f"   {nm:42s}"," ".join(f"{al} deg off: {slide(ax,tw,.4,sa,al):.0f} N;" for al in (0,30,45,60)))
print("   jams for ever when the slot is turned further than",round(math.degrees(math.atan(1/.4))),"degrees (friction 0.4),",round(math.degrees(math.atan(1/.6))),"degrees (sandy 0.6)")
print("   tilt the play allows: along the way out",round(math.degrees(math.atan(.6/7.4)),1),"across",round(math.degrees(math.atan(.6/13)),1),"neck",round(math.degrees(math.atan(.5/4.0)),1),"degrees")
print("   push of the rover (0.26 of its weight on sand, 0.5 on firm ground):",{m:(round(.26*m*G),round(.5*m*G)) for m in ROV})
def lateral(c,ph,L=100.,e=14.):   # Broms-like short pile, load e above the ground, width of the core 9 mm: passive wedge 3 Kp / 9 c
    kp=math.tan(rad(45+ph/2))**2; b=9.; best=0
    for z0 in range(30,96):       # turning point
        p=lambda z:3*kp*16e-6*z*b*1.+min(9,2+7*z/27)*c*1e-3*b
        F1=sum(p(z) for z in range(0,z0)); F2=sum(p(z) for z in range(z0,100)); M=sum(p(z)*(z+e) for z in range(0,z0))-sum(p(z)*(z+e) for z in range(z0,100))
        if M<=0: continue
        return F1-F2
    return 0
print("   side force that tips the screw in the ground, load at the head:",{n:round(lateral(v[3][1],v[4][1])) for n,v in SOIL.items()})
print("   14 turns: an error of 1 % in the number of turns is",round(.01*14*360),"degrees; 0.1 s at 64 turns a minute is",round(.1*64/60*360),"degrees")
# ---- 5 line
print("\n5. LINE AT THE NECK"); e=.35*3.45*1.27
print(f"   loop on a round neck, friction 0.35: a tight line stands {e:.1f} mm beside the middle and then slips: no winding while the line is tight and free")
print(f"   loop caught (knot, sand, flat): 14 turns take {14*2*math.pi*3.95:.0f} mm of line, and the line gets 14 twists")
for z in (1,.5,0): 
    zn=6+110*z; ang=math.degrees(math.atan2(134-zn,81)); print(f"   screw {110*z:.0f} mm above its end: line rises {ang:.0f} degrees, at the edge of the spindle (10.2 mm) it is {(10.2-3.45)*math.tan(rad(ang)):.1f} mm up, room 4.5 mm above the neck's middle; line needed {math.hypot(81,134-zn):.0f} mm")
print("\n6. WINDING WITH WHEELS"); 
for v0 in (6.1,12): print(f"   drum radius {v0}: {2*math.pi*v0*64/60:.0f} mm/s loaded, {2*math.pi*v0*92/60:.0f} mm/s nearly free. Wheel 80 mm: {2*v0/80*64:.1f} turns a minute")
print("   loose line made in 10 s if the wheels are 10 % faster than the line:",round(.1*2*math.pi*8*70/60*10),"mm =",round(.1*2*math.pi*8*70/60*10/(2*math.pi*8),1),"turns on the drum; 5 m need",round(5000/(2*math.pi*8.6*70/60)),"s")
