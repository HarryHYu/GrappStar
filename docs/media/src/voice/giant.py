"""giant.py: makes a take much bigger. big(x, low, sub, metal): pitch and throat lower by `low` half tones at the same speed, a soft copy one octave below, warm chest, a little grit, a hint of a big metal chest."""
import numpy as np, subprocess
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR=48000
def ff(x,af):
    r=subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",af,"-f","f32le","-ar",str(SR),"-ac","1","-"],input=x.astype(np.float32).tobytes(),stdout=subprocess.PIPE,check=True); return np.frombuffer(r.stdout,np.float32).copy()
def shift(x,st,tempo=1.0): return ff(x,"rubberband=pitch=%.5f:tempo=%.4f:pitchq=quality:transients=smooth:detector=soft:window=long"%(2**(st/12),tempo))
def lower(x,st,room=None):
    """played slower, like a tape: pitch and throat both get bigger without smearing; only if it gets longer than its place the speed is brought back"""
    r=2**(st/12); L=len(x)/SR/r; t=max(1.0,L/room) if room else 1.0; return ff(x,"asetrate=%d,aresample=48000"%round(SR*r)+(",atempo=%.5f"%t if t>1.002 else ""))
def bp(lo,hi,n=2): return butter(n,[lo,hi],"band",fs=SR,output="sos")
def big(x,low=-4,sub=0.22,metal=0.10,grit=0.35,room=None):
    y=lower(x,low,room); s=ff(y,'asetrate=24000,aresample=48000,atempo=2.0'); y=np.concatenate([y,np.zeros(int(0.3*SR),np.float32)]); n=len(y); s=np.pad(s,(0,max(0,n-len(s))))[:n]; y=y/np.abs(y).max(); s=s/np.abs(s).max()
    s=sosfiltfilt(bp(38,420),s); z=y+sub*s/ (np.abs(s).max()+1e-9)*np.abs(y).max()
    z=z+0.55*sosfiltfilt(bp(70,210,1),z)+0.45*sosfilt(bp(2200,5200,1),z)                 # chest, and clear words
    z=z/np.abs(z).max(); d=np.tanh(3.2*z)/np.tanh(3.2); z=(1-grit)*z+grit*d*0.8
    if metal:
        g=np.random.default_rng(3); m=int(0.32*SR); t=np.arange(m)/SR; h=g.standard_normal(m)*np.exp(-t/0.07)*0.02
        for a,f in ((0.011,0.6),(0.0173,0.45),(0.0269,0.3)): h[int(a*SR)]+=f
        z=z+metal*sosfilt(bp(120,3800,1),fftconvolve(z,h)[:len(z)])*2.0
    z=sosfilt(butter(2,42,"high",fs=SR,output="sos"),z); return (z/np.abs(z).max()*0.8).astype(np.float32)
