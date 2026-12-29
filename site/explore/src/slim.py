"""Makes the website's films and pictures lighter without a visible change. Same names, same sizes in pixels.
    python site/explore/src/slim.py <website>/site [--dry]      (needs ffmpeg with libx264, numpy and Pillow)
A file is only replaced when the new one looks the same (structural similarity, SSIM, on every picture of a film) and is clearly smaller.
What was done is remembered in <site>/src/slim.json, so running it again does nothing to files it has already made (no loss on loss)."""
import os, sys, io, json, re, glob, hashlib, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

SITE = os.path.abspath(sys.argv[1]); DRY = "--dry" in sys.argv
OUTSIDE = os.path.join(os.path.dirname(SITE), "site_sources")          # the note of what was done lies outside the published folder, if there is such a place
BOOK = os.path.join(OUTSIDE if os.path.isdir(OUTSIDE) else os.path.join(SITE, "src"), "slim.json"); done = json.load(open(BOOK)) if os.path.exists(BOOK) else {}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:20]
FILM_SSIM, PIC_SSIM = 0.984, 0.975            # 1 = identical


def film_ssim(a, b):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a, "-i", b, "-lavfi", "[0:v]settb=AVTB,setpts=N[x];[1:v]settb=AVTB,setpts=N[y];[x][y]ssim", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.findall(r"All:([0-9.]+)", r.stderr)[-1])


def film(path, tmp):
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=bit_rate", "-of", "csv=p=0", path], text=True).strip()
    audio = ["-an"] if not probe else ["-c:a", "copy"] if probe.split()[0].isdigit() and int(probe.split()[0]) <= 100000 else ["-c:a", "aac", "-b:a", "96k"]
    old = os.path.getsize(path)
    for crf in (34, 32, 30, 28, 26):                # the smallest first that still looks the same
        out = os.path.join(tmp, f"{crf}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow", "-tune", "film", "-crf", str(crf), "-pix_fmt", "yuv420p", "-threads", "2", *audio, "-movflags", "+faststart", out], check=True)
        if os.path.getsize(out) > 0.9 * old: return None
        if film_ssim(path, out) >= FILM_SSIM: return out
    return None


def ssim(a, b):
    """mean structural similarity of two grey pictures, over 8 x 8 blocks"""
    def blocks(x): h, w = (x.shape[0] // 8) * 8, (x.shape[1] // 8) * 8; return x[:h, :w].reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(-1, 64)
    x, y = blocks(a), blocks(b); mx, my = x.mean(1), y.mean(1); vx, vy = x.var(1), y.var(1); c = ((x - mx[:, None]) * (y - my[:, None])).mean(1)
    s = ((2 * mx * my + 6.5) * (2 * c + 58.5)) / ((mx ** 2 + my ** 2 + 6.5) * (vx + vy + 58.5))
    return float(s.mean()), float(np.percentile(s, 1))


def picture(path, tmp):
    im = Image.open(path)
    if getattr(im, "is_animated", False) or im.mode in ("P", "LA") : return None
    old = os.path.getsize(path); ext = path.rsplit(".", 1)[1].lower()
    grey = lambda i: np.asarray(i.convert("RGBA" if i.mode == "RGBA" else "RGB").convert("L"), np.float64)
    ref = grey(im)
    for q in (46, 54, 62, 70, 76, 82):
        out = os.path.join(tmp, f"{q}.{ext}")
        if ext == "webp": im.save(out, "WEBP", quality=q, method=6)
        else: im.convert("RGB").save(out, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(out) > 0.9 * old: return None
        new = Image.open(out)
        if im.mode == "RGBA" and new.mode != "RGBA": return None
        mean, worst = ssim(ref, grey(new))
        if mean >= PIC_SSIM and worst >= 0.80: return out
    return None


def one(path):
    rel = os.path.relpath(path, SITE).replace(os.sep, "/"); old = os.path.getsize(path)
    if done.get(rel) == sha(path): return rel, old, old
    with tempfile.TemporaryDirectory() as tmp:
        out = (film if path.endswith(".mp4") else picture)(path, tmp)
        if out and not DRY: shutil.copyfile(out, path)
        new = os.path.getsize(out) if out else old
    if not DRY: done[rel] = sha(path)
    return rel, old, new


if __name__ == "__main__":
    files = [f for pat in ("media/**/*.mp4", "media/**/*.webp", "media/**/*.jpg", "papers/**/*.webp", "papers/**/*.jpg") for f in glob.glob(os.path.join(SITE, pat), recursive=True) if os.path.getsize(f) > 20000]
    with ThreadPoolExecutor(3) as pool: rows = list(pool.map(one, sorted(files)))
    if not DRY: os.makedirs(os.path.dirname(BOOK), exist_ok=True); json.dump(done, open(BOOK, "w"), indent=0, sort_keys=True)
    for kind, test in (("films", lambda r: r.endswith(".mp4")), ("pictures", lambda r: not r.endswith(".mp4"))):
        k = [r for r in rows if test(r[0])]; print(f"{kind}: {len(k)} files, {sum(r[1] for r in k) / 1e6:.2f} -> {sum(r[2] for r in k) / 1e6:.2f} MB ({sum(r[2] < r[1] for r in k)} made smaller)")
