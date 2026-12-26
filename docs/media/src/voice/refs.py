import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer; from scipy.signal import resample_poly
tk=Tokenizer(); s=ort.InferenceSession("m/kokoro.onnx",providers=["CPUExecutionProvider"])
TX=["We were built for this moment.","When the ground gives way, we do not push. We throw our anchor ahead... and we pull!","Is it easy? No. But it works.","Well... most of the time."]
S=lambda v: np.fromfile(f"m/{v}.bin",np.float32).reshape(-1,1,256)
for name,st,num in [("prime1",S("am_onyx"),118),("prime2",0.6*S("am_onyx")+0.4*S("am_fenrir"),128),("prime3",0.6*S("am_onyx")+0.4*S("bm_lewis"),120)]:
    out=[]
    for t in TX:
        ids=tk.tokenize(tk.phonemize(t,"en-us")); x=s.run(None,{"input_ids":np.array([[0,*ids,0]],np.int64),"style":st[len(ids)],"speed":np.array([0.94*num/100],np.float32)})[0].squeeze(); out+=[resample_poly(x,num,100).astype(np.float32),np.zeros(5000,np.float32)]
    x=np.concatenate(out); sf.write(f"ref/{name}.wav",x/np.abs(x).max()*0.7,24000)
