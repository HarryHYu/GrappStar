"""mixsong.py OUT.wav: effects + old music + the voice, and the student's song over the build part (the new opening to the cut to Earth)"""
import sys,json,subprocess,re,numpy as np,soundfile as sf; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say, timeline as TL, giant
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
SR=48000; OUT=sys.argv[1]; P=json.load(open("pick_man2.json")); E,_=sf.read("stems/ready_effects.wav",dtype="float32"); M,_=sf.read("stems/ready_music.wav",dtype="float32"); n=len(E); SONG,_=sf.read("song/s.wav",dtype="float32")
DROP=4.405; BU=TL.start('bu1b_dart'); IN=BU+1.5; T0=IN-DROP; FALL=TL.start('bu3b_drop')+0.45; LAND=FALL+1.05; CUT=TL.start('ea1b_stuck')                      # the drop on the snap of the dart; nothing while it falls; the drop again when it lands; out with the cut to Earth
ST=[TL.start(k)+a for k,a,d,_ in say.SAY]+[TL.start('en3_card')+6]; Q=[]
for i,(k,a,d,s) in enumerate(say.SAY):
    room=min(d+1.0,ST[i+1]-ST[i]-0.12); p=P[str(i)]
    if i==18: Q.append((120.55,p["file"],p["pitch"],2.95))
    elif i==19: Q+=[(123.55,"song/19a.wav",p["pitch"],2.42),(BU+2.85,"song/19b.wav",p["pitch"],2.2)]
    elif i==20: Q.append((BU+5.15,p["file"],p["pitch"],3.4))
    else: Q.append((ST[i],p["file"],p["pitch"],room))
hp=butter(2,75,"high",fs=SR,output="sos"); band=butter(2,[250,5000],"band",fs=SR,output="sos"); pres=butter(1,[2500,5500],"band",fs=SR,output="sos"); rms=lambda q: 20*np.log10(np.sqrt((q**2).mean())+1e-9)
def comp(x,thr=-20,ratio=2.5): e=np.sqrt(np.maximum(sosfiltfilt(butter(1,12,"low",fs=SR,output="sos"),x**2),1e-10)); l=20*np.log10(e); return x*10**(-np.maximum(l-thr,0)*(1-1/ratio)/20)
inside=lambda t: T0-0.3<=t<CUT
def window(t0,t1,r0=0.35,r1=0.03):
    g=np.ones(n,np.float32); i,j=int(t0*SR),int(t1*SR); m,k=int(r0*SR),int(r1*SR); g[i:j]=0; g[i-m:i]=np.linspace(1,0,m); g[j:j+k]=np.linspace(0,1,k); return g[:,None]
base=E*(1+0.5*(1-window(T0,CUT,0.03,0.03)))+M*window(T0,CUT); m1=sosfilt(band,base.mean(1)); v=np.zeros(n,np.float32); gb=np.zeros(n,np.float32); gs=np.zeros(n,np.float32); ends=[]
for t0,f,pitch,room in Q:
    x,sr=sf.read(f,dtype="float32"); x=resample_poly(x,2,1).astype(np.float32); x=giant.lower(x,-0.7-min(0.7,max(0,12*np.log2(pitch/104))),room)
    x=sosfilt(hp,x); x=x+0.25*sosfilt(pres,x); e=np.abs(x); loud=e>0.02*e.max(); x=comp(x*10**((-18-rms(x[loud]))/20)); x=x*10**(((-15.8 if inside(t0) else -17)-rms(x[loud]))/20); r=int(0.006*SR); x[:r]*=np.linspace(0,1,r); x[-4*r:]*=np.linspace(1,0,4*r)
    t=int(t0*SR); L=min(len(x),n-t); v[t:t+L]+=x[:L]; ends.append((t0,t0+L/SR)); b=rms(m1[t:t+L]); want=-29.5 if 226.5<=t0<234.5 else -32; g=min(0,max(want-b,-13)); a,z=int(0.35*SR),int(0.4*SR); p,q=max(0,t-a),min(n,t+L+z); w=np.ones(q-p)*g; w[:t-p]=np.linspace(0,g,t-p); w[t-p+L:]=np.linspace(g,0,q-t-L); gb[p:q]=np.minimum(gb[p:q],w)
    if inside(t0): d=-6.0 if t0>LAND else -9.5; a,z=int(0.12*SR),int(0.30*SR); p,q=max(0,t-a),t+L+z; w=np.ones(q-p)*d; w[:t-p]=np.linspace(0,d,t-p); w[t-p+L:]=np.linspace(d,0,q-t-L); gs[p:q]=np.minimum(gs[p:q],w)
for a,b in zip(ends,ends[1:]):
    if b[0]<a[1]-0.01: print("TWO AT ONCE",a,b)
S=np.zeros((n,2),np.float32)
def play(t0,t1,pos,fin,fout): i,j,k=int(t0*SR),int(t1*SR),int(pos*SR); y=SONG[k:k+j-i].copy(); a,b=int(fin*SR),int(fout*SR); y[:a]*=np.linspace(0,1,a)[:,None]; y[-b:]*=np.linspace(1,0,b)[:,None]; S[i:i+len(y)]+=y
play(T0,FALL,0.0,0.005,0.02); play(LAND,CUT+0.03,DROP,0.002,0.03)
base=base*10**(gb/20)[:,None]+v[:,None]
sf.write("tmp_b.wav",base*0.5,SR,subtype="PCM_24"); r=subprocess.run(["ffmpeg","-hide_banner","-i","tmp_b.wav","-af","ebur128=framelog=quiet","-f","null","-"],capture_output=True,text=True).stderr; I=float(re.findall(r"I:\s+(-[\d.]+)",r)[-1]); G=10**((-15.0-I)/20)*0.5
LEV=float(sys.argv[2]) if len(sys.argv)>2 else -4.0
y=base*G+S*(10**((LEV+gs)/20))[:,None]; sf.write(OUT,y*0.5,SR,subtype="PCM_24"); print("done; gain %.1f dB; voice in the build part from %s"%(20*np.log10(G),[tuple(round(q,1) for q in e) for e in ends if inside(e[0])]))
