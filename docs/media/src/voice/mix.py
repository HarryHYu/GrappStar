"""mix.py VOICE OUT.wav: puts the chosen takes (pick_VOICE.json) at their times over the version with room for a voice"""
import sys, json, numpy as np, soundfile as sf; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say, timeline as TL
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
import giant; V,OUT=sys.argv[1:3]; KW=json.loads(sys.argv[3]) if len(sys.argv)>3 else None; LOW=float(sys.argv[4]) if len(sys.argv)>4 else 0; SR=48000; bed,_=sf.read("room.wav",dtype="float32"); pick=json.load(open(f"pick_{V}.json")); n=len(bed); v=np.zeros(n,np.float32); gain=np.zeros(n,np.float32)
hp=butter(2,75,"high",fs=SR,output="sos"); band=butter(2,[250,5000],"band",fs=SR,output="sos"); pres=butter(1,[2500,5500],"band",fs=SR,output="sos"); m=sosfilt(band,bed.mean(1))
rms=lambda q: 20*np.log10(np.sqrt((q**2).mean())+1e-9)
def comp(x,thr=-20,ratio=2.5):                                                      # evens out loud and soft words
    e=np.sqrt(np.maximum(sosfiltfilt(butter(1,12,"low",fs=SR,output="sos"),x**2),1e-10)); l=20*np.log10(e); return x*10**(-np.maximum(l-thr,0)*(1-1/ratio)/20)
rep=[]; ST=[TL.start(k)+a for k,a,d,_ in say.SAY]+[TL.start(say.SAY[-1][0])+6]
for i,(k,a,d,s) in enumerate(say.SAY):
    x,sr=sf.read(pick[str(i)]["file"],dtype="float32"); x=resample_poly(x,SR//sr,1); f=pick[str(i)].get("faster",1.0)
    if LOW: p=pick[str(i)].get('pitch',0); x=giant.lower(x.astype(np.float32),LOW-(min(0.7,max(0,12*np.log2(p/104))) if p else 0),min(d+1.0,ST[i+1]-ST[i]-0.12))
    if KW: free=min(d+1.0,ST[i+1]-ST[i]-0.15); x=giant.big(x,room=max(free,0.9*d),**KW)
    x=sosfilt(hp if not KW else butter(2,45,"high",fs=SR,output="sos"),x); x=x+(0.25 if not KW else 0.45)*sosfilt(pres,x); e=np.abs(x); loud=e>0.02*e.max(); x=comp(x*10**((-18-rms(x[loud]))/20)); x=x*10**((-17-rms(x[loud]))/20)
    r=int(0.006*SR); x[:r]*=np.linspace(0,1,r); x[-r*4:]*=np.linspace(1,0,r*4)
    t=int(ST[i]*SR); L=min(len(x),n-t); v[t:t+L]+=x[:L]; b=rms(m[t:t+L]); want=-29.5 if k=="ea5b_flip" else -32; g=min(0,max(want-b,-13)); ed=int(0.35*SR); p,q=max(0,t-ed),min(n,t+L+int(0.4*SR)); w=np.ones(q-p)*g; w[:t-p]=np.linspace(0,g,t-p); w[t-p+L:]=np.linspace(g,0,q-t-L); gain[p:q]=np.minimum(gain[p:q],w); rep.append((round(b,1),round(g,1)))
y=bed*10**(gain/20)[:,None]+v[:,None]; sf.write(OUT,y*0.5,SR,subtype="PCM_24"); sf.write(OUT.replace(".wav","_only.wav"),v*0.5,SR,subtype="PCM_16"); print("most turned down: %.1f dB"%min(r[1] for r in rep),"; lines where the music goes down more than 4 dB:",[i for i,r in enumerate(rep) if r[1]<-4])
