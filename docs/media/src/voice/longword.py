"""longword.py IN.wav OUT.wav: the spoken title, two beats for GRAPP and two for STAR. Only the vowels are drawn out (pieces of the voice laid over each other where they fit best), the consonants keep their snap"""
import sys, numpy as np, soundfile as sf
from numpy.lib.stride_tricks import sliding_window_view as win
BEAT=60/83.95; x,sr=sf.read(sys.argv[1]); x=x.mean(1) if x.ndim>1 else x; V1,V2=0.17,0.92          # where the two vowels begin in the take
s2=V1+2*BEAT                                                                                          # the second one two beats after the first
def stretch(a,b,k):
    """x from a to b (s), k times as long"""
    i0,i1=int(a*sr),int(b*sr); n=int((i1-i0)*k); W=int(.046*sr)//2*2; H=W//2; R=int(.009*sr); w=np.hanning(W+1)[:-1]; y=np.zeros(n+2*W); g=np.zeros(n+2*W); X=np.r_[x,np.zeros(4*W)]; last=None
    for o in range(0,n+H,H):
        c=i0+int((o-H)/k) if o else i0-H; c=max(c,0)
        if last is not None: want=X[last+H:last+H+W]; lo=max(c-R,0); q=win(X[lo:c+R+W],W); e=(q*want).sum(1)/np.sqrt((q**2).sum(1)+1e-9); c=lo+int(np.argmax(e))
        y[o:o+W]+=X[c:c+W]*w; g[o:o+W]+=w; last=c
    return (y/np.maximum(g,1e-3))[H:H+n]
def join(parts,f=.008):
    m=int(f*sr); y=parts[0]
    for p in parts[1:]: r=np.linspace(0,1,m); y=np.r_[y[:-m],y[-m:]*np.cos(r*np.pi/2)**2+p[:m]*np.sin(r*np.pi/2)**2,p[m:]]
    return y
raw=lambda a,b: x[int(a*sr):int(b*sr)].copy()
G=join([raw(0,.20),stretch(.20,.38,1.35),stretch(.372,.54,2.35),raw(.532,.645)]); k=int(.06*sr); G[-k:]*=np.linspace(1,0,k)
ST=join([stretch(.655,.83,1.25),raw(.83,.97),stretch(.97,1.50,1.75),raw(1.50,1.99)]); lead=(.83-.655)*1.25+(V2-.83)-.008; k=int(.012*sr); ST[:k]*=np.linspace(0,1,k)
at=int((s2-lead)*sr); y=np.zeros(at+len(ST)); y[:len(G)]+=G; y[at:]+=ST; print("GRAPP %.2f s, pause %.2f s, whole word %.2f s, vowels at %.2f and %.2f"%(len(G)/sr,(at-len(G))/sr,len(y)/sr,V1,s2)); sf.write(sys.argv[2],y.astype(np.float32),sr,subtype="FLOAT")
