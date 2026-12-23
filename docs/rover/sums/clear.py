import numpy as np, json
from PIL import Image, ImageDraw
from model import *
R=np.array([[.829,0,.559],[0,1,0],[-.559,0,.829]])
v,f=posed("launch_dart"); r=v@R.T
print("dart world",v.min(0).round(),v.max(0).round(),"| rail frame",r.min(0).round(),r.max(0).round())
for n in ("launch_sleeve","launch_pin_yoke_l","launch_pin_gate_l","launch_pin_yoke_r","launch_pin_gate_r","motor_gearbox","motor_cover","frame_ebay","base_jetson","winch_shaft","winch_drum"):
    v,f=posed(n); print(n,v.min(0).round(),v.max(0).round())
S=2; W,HH=int(300*S),int(320*S)
for top in (25,45):
    im=Image.new("L",(W,HH),0); d=ImageDraw.Draw(im); who={}
    for n in J["rows"]:
        if n.startswith(("frame_deck","launch_line","launch_dart")): continue
        v,f=posed(n)
        if v[:,2].min()>DECK_TOP+top: continue
        t=v[f]; t=t[t[:,:,2].min(1)<DECK_TOP+top]
        # cut the triangles at the height (keep it simple: clip by moving the high corners down along the edges)
        for q in t:
            p=[]
            for i in range(3):
                a,b=q[i],q[(i+1)%3]
                if a[2]<=DECK_TOP+top: p.append(a)
                if (a[2]-DECK_TOP-top)*(b[2]-DECK_TOP-top)<0: k=(DECK_TOP+top-a[2])/(b[2]-a[2]); p.append(a+k*(b-a))
            if len(p)>2: d.polygon([((x+200)*S,(y+90)*S) for x,y,_ in p],fill=255)
    A=np.array(im)>0
    im.transpose(Image.FLIP_TOP_BOTTOM).save(f"deck_{top}.png")
    for w in (15,25):
        ac=[x for x in range(-184,54-w,2) if not A[int((-83+90)*S):int((196+90)*S),int((x+200)*S):int((x+w+200)*S)].any()]
        al=[y for y in range(-83,196-w,2) if not A[int((y+90)*S):int((y+w+90)*S),int((-184+200)*S):int((53+200)*S)].any()]
        print("up to",top,"over the deck: free band",w,"wide across at x",ac[:1],ac[-1:],len(ac)," along at y",al[:1],al[-1:],len(al))
