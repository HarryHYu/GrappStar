from pic import *
import sys; import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")+"/"
def ld(o,n): z=np.load(f"{o}/{n}.npz"); return trimesh.Trimesh(z["v"],z["f"],process=False)
A=ld(D+"../out37","drill_leg_L_auger"); B=ld(sys.argv[1],"drill_leg_L_auger"); red=(178,58,72)
V=View([1,0,0],[0,0,1],(58,0,0),1500,300,13)
a=V.draw([(A,red,None)]); b=V.draw([(B,red,None)])
label(a,V,[("thread 16.0 wide",(71.6,0,8.0),(150,-20)),("point 102.6 from the axle",(102.6,0,0),(-60,110))],22)
label(b,V,[("thread 13.0 wide",(73.5,0,6.5),(150,-40)),("point 106.6: 4 longer",(106.6,0,0),(-90,110)),("core the same",(60,0,-4.3),(0,80))],22)
pair([a,b],["TODAY (round 9)","NEXT ROUND"],"The drill, from the side, same scale",D+"pics/1_drill_outside.png",down=True,foot="A third less turning force for the motor in the same ground. Calculated, not tested in soil.")
W=View([1,0,0],[0,0,1],(24,0,0),1000,560,27); pics=[]
for m in (A,B):
    r,c=half(m,1,0.0,"above"); pics.append(W.draw([(r,red,c)]))
label(pics[0],W,[("flat ring 27 deep:\na tree of support grows up to it",(35.8,0,7.5),(-190,330)),("square groove for the wire",(10.4,0,8.6),(190,60))],20)
label(pics[1],W,[("one slope of 45 degrees:\nno support",(37.5,0,6.2),(-190,300)),("groove with a sloping roof",(11.2,0,8.55),(190,70))],20)
pair(pics,["TODAY (round 9)","NEXT ROUND"],"The drill's thick end cut open (orange = cut). It prints standing on the left end",D+"pics/2_drill_inside.png",foot="Support inside the thick end, sliced with the same settings: before and after are in the table of CANDIDATE.md")
