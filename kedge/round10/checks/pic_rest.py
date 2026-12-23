"""before/after pictures of the body, arm, covers, tray, leg and the folded dart.   python pic_rest.py OUT38"""
import os
from pic import *
import sys, json
O7,O8=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/out37",sys.argv[1]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","pics")+"/"
def ld(o,n):
    P={p["name"]:p for p in json.load(open(o+"/parts.json"))["parts"]}; z=np.load(f"{o}/{n}.npz"); v=np.asarray(z["v"],float); q=P[n]
    while True:
        v=v+np.array(q["pos"],float)
        if not q.get("parent"): break
        q=P[q["parent"]]
    return trimesh.Trimesh(v,z["f"],process=False)
blk,wht,red,met,org=(88,94,104),(226,226,222),(178,58,72),(150,160,172),(217,140,70); H=["TODAY (round 9)","NEXT ROUND"]
which=sys.argv[2:] or list("3456789")+["0"]
if "3" in which:                                               # body: the well of the leg motor
    V=View([0,-1,0],[0,0,1],(33,0,3),760,760,15.5); ims=[]
    for o in (O7,O8): r,c=half(ld(o,"frame"),0,33.0,"above"); ims.append(V.draw([(r,blk,c)]))
    label(ims[0],V,[("flat ceiling, 12 x 10,\n38 deep: full of support",(33,0,18.8),(0,150))],20); label(ims[1],V,[("raised in the middle: the motor stops\non the two slopes, nothing touches the flat",(33,0,20.2),(0,165))],20)
    pair(ims,H,"The body cut open at the leg motor (orange = cut)",D+"3_body_leg_motor_hole.png",foot="It prints this way up. The motor stops at the same height as before.")
if "4" in which:
    V=View([0,0,1],[0,1,0],(72,23,11),720,640,27); ims=[]
    for o in (O7,O8): r,c=half(ld(o,"drill_leg_L"),0,72.0,"above"); ims.append(V.draw([(r,blk,c)]))
    label(ims[0],V,[("flat ceiling of the tube:\nsupport all along inside",(72,28.2,11),(0,120))],20); label(ims[1],V,[("raised in the middle:\nleft over support does not touch\nthe motor, thinnest wall 1.2",(72,29.3,11),(0,170))],20)
    pair(ims,H,"The arm's round tube cut across (orange = cut). It prints this way up",D+"4_arm_tube.png",foot="The drill motor sits in this tube. The same change is in the left and the right arm.")
if "5" in which:
    V=View([0,1,0],[0,0,1],(110,11.7,14.6),760,640,95); W=View([0,1,0],[0,0,1],(110,10.9,1.0),760,640,95); a=[]; b=[]
    for o in (O7,O8):
        it=[]
        for n,c_ in (("frame",blk),("cover_top",wht),("cover_belly",wht),("deck",(70,120,170))): r,c=half(crop(ld(o,n),(108,5,-3),(111,15,20)),0,110.0,"below"); it.append((r,c_,c))
        a.append(V.draw(it)); zc=ld(o,"deck").bounds[:,2]; W.c[2]=zc.mean(); b.append(W.draw(it))
    label(a[0],V,[("0.05",(110,13.12,15.9),(90,60)),("cover",(110,11.5,16.9),(-150,-40)),("body",(110,12.2,13.0),(-160,60))],22)
    label(a[1],V,[("0.15",(110,13.07,15.9),(90,60)),("cover",(110,11.5,16.9),(-150,-40)),("body",(110,12.2,13.0),(-160,60))],22)
    pair(a,H,"Cover edge over the body's wall, cut across, very close (6 mm wide)",D+"5a_cover_gap.png",foot="Cover 26.20 wide today, 26.00 next. In the front and at the tail it goes between two walls 26.30 apart.")
    zt=ld(O8,"deck").bounds[1][2]
    label(b[0],W,[("0.15",(110,11.08,zt-.6),(60,110)),("wide tray",(110,9.6,zt-.5),(-120,-110))],22); label(b[1],W,[("0.20",(110,11.05,zt-.6),(60,110)),("wide tray",(110,9.6,zt-.5),(-120,-110))],22)
    pair(b,H,"Edge of the wide tray beside the body's wall, cut across, very close",D+"5b_tray_gap.png")
if "6" in which:
    V=View([1,0,0],[0,0,1],(33,9.5,14.5),700,640,60); a=[]
    for o in (O7,O8):
        it=[]
        for n,c_ in (("righting_leg",blk),("leg_coupler_L",org)): r,c=half(crop(ld(o,n),(26,6,8),(40,12,21)),1,9.0,"above"); it.append((r,c_,c))
        a.append(V.draw(it))
    label(a[0],V,[("0.03 each side",(33-2.40,9,14.5+1.38),(-30,-190)),("small six sided pin",(33,9,13),(-120,190))],22); label(a[1],V,[("0.06 each side,\nits own number now",(33-2.43,9,14.5+1.40),(-20,-190)),("small six sided pin",(33,9,13),(-120,190))],22)
    pair(a,H,"The leg's six sided hole with its pin, cut across, very close",D+"6_leg_hole.png")
if "7" in which:
    V=View([1,0,0],[0,0.55,1],(80,0,2),1560,560,9.3); ims=[]
    for o in (O7,O8):
        P=[p["name"] for p in json.load(open(o+"/parts.json"))["parts"] if p.get("printable")]
        ims.append(V.draw([(ld(o,n),red if "auger" in n else wht if n in("cover_top","cover_belly","hatch") else (60,62,66) if n=="nose" else blk,None) for n in P]))
    label(ims[0],V,[("point 7.4 before the tail end",(152.6,-23,11),(-190,150))],20); label(ims[1],V,[("point 3.4 before the tail end",(156.6,-23,11),(-190,150))],20)
    pair(ims,H,"The folded dart as it lies in the launcher",D+"7_folded.png",down=True,foot="Everything else outside is where it is today: rail, yoke, bumpers and pusher meet the same faces.")
if "8" in which:                                               # the tail corner and the drill on its way out, arm at 5 degrees, the worst turn of the drill
    import math
    from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
    V=View([1,0,0],[0,1,0],(143,-19,0),760,520,21); ims=[]
    for o,turn in ((O7,200),(O8,240)):
        z=np.load(o+"/drill_leg_R_auger.npz"); a=trimesh.Trimesh(z["v"],z["f"],process=False); a.apply_transform(TM([50,-23,11])@RM(math.radians(5),[0,1,0])@RM(math.radians(turn),[1,0,0]))
        zc=2.2; fr,cf=half(crop(ld(o,"frame"),(120,-30,-20),(160,0,20)),2,zc,"below"); au,ca=half(crop(a,(110,-40,-20),(170,0,30)),2,zc,"below"); ims.append(V.draw([(fr,blk,cf),(au,red,ca)]))
    label(ims[0],V,[("the thread hits the body's\ntail corner by up to 1.7",(147.3,-19.8,2.2),(-150,-190))],20); label(ims[1],V,[("a slope on the corner: about 0.5 of room\nin every turn of the drill",(148.6,-18.5,2.2),(-130,-190))],20)
    pair(ims,H,"Arms 5 degrees out, seen from above, cut level at the drill (orange = cut)",D+"8_tail_corner.png",foot="The worst turn of the drill is drawn. The arms start alone, with the drills standing still in any turn.")

if "9" in which:                                               # hook ends of the top cover, seen from below; socket block corner, cut level
    V=View([1,0,0],[0,-1,0],(68.5,0,12),700,640,24); ims=[]
    for o in (O7,O8):
        c=ld(o,"cover_top"); V.n=np.array([0,0,-1.]); ims.append(V.draw([(crop(c,(58,-14,0),(84,14,14.6)),(196,200,206),None)]))
    label(ims[0],V,[("square corner",(65.4,10.6,12),(150,40)),("sloped corner",(65.8,-10.4,12),(150,-40))],20); label(ims[1],V,[("both sloped",(65.8,10.4,12),(150,40)),("sloped corner",(65.8,-10.4,12),(150,-40))],20)
    pair(ims,H,"Front ends of the top cover's two hooks, seen from below",D+"9_hook_ends.png",foot="A square end can catch when the cover is pushed on. Today 4 of the 8 hook ends are square, by a slip in the CAD.")
if "0" in which:
    V=View([0,1,0],[1,0,0],(147,0,-11),900,420,30); V.n=np.array([0,0,1.]); ims=[]
    for o in (O7,O8): r,c=half(crop(ld(o,"frame"),(138,-15,-21),(157,15,0)),2,-11.0,"below"); ims.append(V.draw([(r,blk,c)]))
    label(ims[0],V,[("sharp corner",(148.2,-11.0,-11),(150,120)),("open slit 0.2",(150.5,-11.55,-11),(130,-30)),("round corner",(147.4,10.2,-11),(-150,120))],20); label(ims[1],V,[("round on both sides",(147.4,-10.2,-11),(170,120)),("round corner",(147.4,10.2,-11),(-150,120))],20)
    pair(ims,H,"The body at the tail, cut level, from above",D+"10_tail_corner_round.png",down=True,foot="Orange = cut. The pull of the rope passes here. A crack starts at a sharp inner corner.")
