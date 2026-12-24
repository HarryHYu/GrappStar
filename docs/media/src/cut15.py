"""A 15 second film out of the finished ones, no new rendering:   python cut15.py [folder of the films] [hero.jpg] [out.mp4]
Hard cuts; small words over the first three seconds; at the end a slow push into the hero picture with the words."""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); MEDIA = os.path.abspath(os.path.join(HERE, ".."))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MEDIA, "film"); HERO = sys.argv[2] if len(sys.argv) > 2 else os.path.join(MEDIA, "hero.jpg"); OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(MEDIA, "film", "cut15.mp4")
#        film         first frame, number of frames (24 a second)
CUTS = [("a_draw2", 106, 28), ("b_shot2", 62, 52), ("c_flight2", 12, 38), ("d_righting2", 3, 22), ("d_righting2", 64, 22), ("d_righting2", 108, 24), ("e_drills2", 62, 34), ("f_pull2", 28, 36), ("g_home3", 150, 42)]          # the landing in three short pieces: down, over, upright
END, FADE, TEXT = 72, 10, ("Designed and simulated.", "Nothing has been fired yet.")          # 298 + 72 - 10 = 360 frames = 15 s
FIRST, LONG = ("Computer pictures.", "Nothing has been fired."), 3.0          # the small words at the start, and how many seconds they stay
MISS = [n for n in dict.fromkeys(c[0] for c in CUTS) if not os.path.exists(os.path.join(F, n + ".mp4"))]
if MISS: sys.exit("not joined yet: " + ", ".join(MISS) + ". The old film stays as it is.")


def small(fn):
    """white words at the bottom left with a dark halo"""
    from PIL import ImageFilter
    a = Image.new("L", (1920, 1080), 0); g = ImageDraw.Draw(a); f = ImageFont.load_default(size=44)
    for i, t in enumerate(FIRST): g.text((72, 896 + 58 * i), t, font=f, fill=255)
    halo = a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(200, int(v * 2.2))); out = Image.new("RGBA", a.size, (0, 0, 0, 0)); out.putalpha(halo); out.paste(Image.new("RGBA", a.size, (255, 255, 255, 255)), (0, 0), a); out.save(fn)


def card(d):
    im = Image.open(HERO).convert("RGB"); W, H = im.size; k = min(W / 16, H / 9); w, h = k * 16, k * 9; x0, y0 = (W - w) / 2, (H - h) / 2; layer = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); g = ImageDraw.Draw(layer); f = ImageFont.load_default(size=74)
    for i, t in enumerate(TEXT): g.text((130, 660 + 104 * i), t, font=f, fill=(255, 255, 255, 255))
    for i in range(END):
        z = 1.0 + 0.05 * i / END; bw, bh = w / z, h / z; b = im.resize((1920, 1080), Image.LANCZOS, box=(x0 + (w - bw) * 0.6, y0 + (h - bh) * 0.6, x0 + (w - bw) * 0.6 + bw, y0 + (h - bh) * 0.6 + bh)); u = min(1.0, max(0.0, (i - 8) / 12)); b = ImageEnhance.Brightness(b).enhance(1 - 0.50 * u); t = layer.copy(); t.putalpha(layer.getchannel("A").point(lambda v: int(v * u))); b.paste(t, (0, 0), t); b.save(f"{d}/{i:04d}.png")


with tempfile.TemporaryDirectory() as d:
    card(d); small(d + "/first.png"); a = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for n, s, k in CUTS: a += ["-i", os.path.join(F, n + ".mp4")]
    a += ["-framerate", "24", "-i", d + "/%04d.png", "-loop", "1", "-framerate", "24", "-t", str(LONG), "-i", d + "/first.png"]; q = "".join(f"[{i}:v]trim=start_frame={s}:end_frame={s + k},setpts=PTS-STARTPTS,fps=24,format=yuv420p,scale=1920:1080,setsar=1[v{i}];" for i, (n, s, k) in enumerate(CUTS)); m = len(CUTS); tot = sum(k for _, _, k in CUTS)
    q += "".join(f"[v{i}]" for i in range(m)) + f"concat=n={m}:v=1:a=0,settb=1/24,fps=24[a0];[{m + 1}:v]format=rgba,fade=t=out:st={LONG - 0.35}:d=0.35:alpha=1[w];[a0][w]overlay=eof_action=pass,format=yuv420p,settb=1/24,fps=24[a];[{m}:v]format=yuv420p,setsar=1,settb=1/24,fps=24[b];[a][b]xfade=transition=fade:duration={FADE / 24}:offset={(tot - FADE) / 24}[o]"
    for crf in (18, 20, 22, 24, 26):
        subprocess.run(a + ["-filter_complex", q, "-map", "[o]", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], check=True)
        if os.path.getsize(OUT) < 9.5e6: break
    print(OUT, os.path.getsize(OUT))
