"""score.py FILES: how natural (trained on people's ratings, 1 to 5), pitch, how lively"""
import sys, numpy as np, soundfile as sf, torch; from scipy.signal import resample_poly
M = torch.jit.load("dl/utmos_cpu.jit", map_location="cpu").eval(); torch.set_num_threads(2)
def mos(x, sr=24000):
    y = (resample_poly(x, 2, 3) if sr == 24000 else x) * 32768
    with torch.no_grad(): return float(M(torch.tensor(y[None].astype(np.float32)), torch.tensor([len(y)]))) if NA == 2 else float(M(torch.tensor(y[None].astype(np.float32))))
NA = len(M.forward.schema.arguments) - 1
def f0(x, sr=24000):
    n = 1200; out = []
    for a in range(0, len(x) - 2 * n, 240):
        s = x[a:a + 2 * n]; 
        if np.sqrt((s ** 2).mean()) < 0.02: continue
        s = s - s.mean(); f = np.fft.rfft(s, 8192); r = np.fft.irfft(np.abs(f) ** 2)[:n]; r /= r[0] + 1e-9; lo, hi = sr // 260, sr // 65; k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > 0.55: out.append(sr / k)
    return np.array(out)
if __name__ == "__main__":
    import re, collections; G = collections.defaultdict(list)
    for p in sys.argv[1:]:
        x, sr = sf.read(p, dtype="float32"); q = f0(x); m = mos(x); st = 12 * np.log2(q / np.median(q)) if len(q) > 5 else np.zeros(2); G[re.sub(r"_\d+(_\d+)?\.wav$", "", p.split("/")[-1])].append((m, np.median(q) if len(q) else 0, st.std(), len(x) / sr)); 
    for g, v in sorted(G.items(), key=lambda t: -np.mean([a[0] for a in t[1]])): v = np.array(v); print("%-18s natural %.2f (lowest %.2f)  pitch %.0f Hz  lively %.1f half tones  %d files" % (g, v[:, 0].mean(), v[:, 0].min(), v[:, 1].mean(), v[:, 2].mean(), len(v)))
