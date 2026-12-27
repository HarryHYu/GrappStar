import sys,json,glob,numpy as np,soundfile as sf,re; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say, timeline as TL; from score import mos; from tough import an
j=json.load(open(glob.glob("mm/*.json")[0]))["lines"]; ST=[TL.start(k)+a for k,a,d,_ in say.SAY]+[TL.start("en3_card")+6]; a,b=int(sys.argv[1]),int(sys.argv[2]); P={}
for i in range(a,b):
    k,_,d,s=say.SAY[i]; c=[]; lim=min(d+1,ST[i+1]-ST[i]-.12)/1.041
    if j["%02d"%i]["text"]!=s: print("OTHER WORDS",i,j["%02d"%i]["text"],"|",s)
    for w,f in (("best","mm/%02d.wav"%i),("second","mm/second/%02d.wav"%i)):
        x,_=sf.read(f,dtype="float32"); m=mos(x); p=an(x)[0]; L=len(x)/24000; c.append((m-0.18*max(0,abs(12*np.log2(p/98))-1)-3*max(0,L/lim-1.0)+(0.08 if w=="best" else 0),f,round(m,2),round(p),round(L,2),round(lim,2),j["%02d"%i][w]["heard"]))
    q=max(c); P[str(i)]=dict(file=q[1],natural=q[2],pitch=q[3],sec=q[4],limit=q[5],heard=q[6])
json.dump(P,open(f"pm_{a}.json","w"))
