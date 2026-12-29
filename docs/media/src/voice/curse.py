"""the man swears at the dart, with a censor beep over every bad word. Same recording as his other sounds. Writes curse/*.wav and adds them to docs/media/src/voice/man_real (only the beeped ones, never the words themselves)"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
Y,sr=sf.read("surf/818978.wav"); Y=Y if Y.ndim==1 else Y.mean(1); Y=sosfiltfilt(butter(2,75,"hp",fs=sr,output="sos"),Y)
def cut(a,b,i=.006,o=.05):
    z=Y[int(a*sr):int(b*sr)].copy(); n,m=int(i*sr),int(o*sr); z[:n]*=np.linspace(0,1,n); z[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2; return z
def loud(y): w=int(.05*sr); e=np.sqrt(np.convolve(y**2,np.ones(w)/w,"same")); return np.percentile(e[e>.05*e.max()],80)
def beep(z,a,b,p,q,k=1.0):
    """cut z runs from a to b in the recording; between p and q nothing of him is left, only the tone"""
    i,j=int((p-a)*sr),int((q-a)*sr); y=z.copy(); g=np.ones(len(z)); f=int(.004*sr); g[i:j]=0; g[max(0,i-f):i]=np.linspace(1,0,min(i,f)); e=min(len(g),j+f); g[j:e]=np.linspace(0,1,e-j)
    y*=g; t=np.arange(j-i)/sr; s=np.sin(2*np.pi*1000*t); s*=np.clip(np.minimum(t,t[-1]-t)/.003,0,1); y[i:j]+=s*loud(z)*1.15*k; return y
C={}; TONE={}
C["curse_what"]=cut(47.90,48.70); C["curse_hell"]=cut(49.80,51.32,o=.08)
def pg(nm,a,b,p,q,keep,k,off=0.0):
    """for families: from a to b; the tone runs from p to q (it may go on after he has stopped); keep: the parts of him that are heard, (from, to, how loud, fade in, fade out)"""
    n=int((b-a)*sr); y=np.zeros(n); ref=loud(cut(a,min(b,off or b)))
    for u,v,g,fi,fo in keep: i=int((u-a)*sr); z=cut(u,v,fi,fo)*g; m=min(len(z),n-i); y[i:i+m]+=z[:m]
    i,j=int((p-a)*sr),int((q-a)*sr); t=np.arange(j-i)/sr; y[i:j]+=np.sin(2*np.pi*1000*t)*np.clip(np.minimum(t,t[-1]-t)/.004,0,1)*ref*k; TONE[nm]=ref*k; return y
C["curse_you_1"]=pg("curse_you_1",76.34,77.40,76.34,76.84,[(76.82,77.38,.30,.05,.10)],1.0)      # nothing of the first word is left, not even its first letter; the "you" only just
C["curse_you_2"]=pg("curse_you_2",78.38,79.42,78.38,78.92,[(78.90,79.40,.50,.05,.12)],1.0)
C["curse_oh"]=pg("curse_oh",82.69,83.92,83.33,83.90,[(82.69,83.335,1.0,.006,.006)],1.3,83.02)        # oh sh, then the tone
C["curse_grr"]=cut(103.47,104.92,o=.06)
for k,z in C.items(): z=(.9/abs(z).max() if k not in TONE else .36/TONE[k])*z; C[k]=z; sf.write("curse/%s.wav"%k,z,sr); print(k,"%.2f s"%(len(z)/sr))
if "add" in sys.argv:
    V="/home/user/grappstar/docs/media/src/voice/man_real"; x,r=sf.read(V+".flac"); t=json.load(open(V+".json")); assert r==sr==48000
    if "curse_what" in t: o=t["curse_what"][0]; x=x[:o]; t={k:v for k,v in t.items() if v[0]<o}
    o=len(x); L=[x]
    for k,z in C.items(): t[k]=[o,o+len(z)]; L+=[z,np.zeros(480)]; o+=len(z)+480
    sf.write(V+".flac",np.concatenate(L),sr,subtype="PCM_16"); json.dump(t,open(V+".json","w"),indent=0); print(len(t),"sounds")
