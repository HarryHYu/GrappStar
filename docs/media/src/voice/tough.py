"""tough.py GROUP...: pitch, how much it moves, how much it creaks (the burping), how much the loudness moves. GROUP = file pattern"""
import sys,glob,numpy as np,soundfile as sf
def an(x,sr=24000):
    n=1200; F=[];C=[];R=[]
    top=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,"same").max())
    for a in range(0,len(x)-2*n,240):
        s=x[a:a+2*n]; e=np.sqrt((s**2).mean())
        if e<0.08*top: continue
        R.append(20*np.log10(e/top)); s=s-s.mean(); f=np.fft.rfft(s,8192); r=np.fft.irfft(np.abs(f)**2)[:n]; r/=r[0]+1e-9; lo,hi=sr//260,sr//45; k=lo+int(np.argmax(r[lo:hi])); z=np.mean(np.abs(np.diff(np.sign(s)))>0)
        if z>0.12: continue                                                                  # s, sh, f: no pitch
        F.append(sr/k); C.append(r[k]*2*n/(2*n-k)<0.5 or sr/k<62)
    F=np.array(F); g=F[~np.array(C)]; return np.median(g),12*np.log2(np.percentile(g,95)/np.percentile(g,5)),100*np.mean(C),np.percentile(R,90)-np.percentile(R,15)
if __name__=="__main__":
    for g in [q for q in sys.argv[1:] if glob.glob(q)]:
        v=np.array([an(sf.read(p,dtype="float32")[0]) for p in sorted(glob.glob(g))]); print("%-26s pitch %3.0f  moves over %4.1f half tones  creaks %2.0f %%  loudness moves %4.1f dB  (%d)"%(g.split("/")[-1],*v.mean(0),len(v)))
