"""66 seconds out of the finished films with a line of text for each part, no new rendering:   python cut60.py [folder of docs/media] [out.mp4]
Every line says what is shown; every number is calculated. Nothing of this version has been fired or tested in soil, the end card says so."""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); MEDIA = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..")); OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(MEDIA, "film", "cut60.mp4"); FPS = 24
# source: film or picture, first frame, frames, slower/faster (1 = as it is), lines of text
CUTS = [("rover_hero.jpg", 0, 120, 1, ("A robot on soft ground has nothing to hold on to.", "Computer pictures. The robot is a stand-in.")),
        ("h_build_dart2", 14, 222, 1, ("So we designed a dart that should hold on.", "Drawn for a hobby printer. Not built like this yet.")),
        ("i_build_launcher2", 50, 236, 1, ("And a launcher that should throw it", "and pull on its line. Drawn, not built.")),
        ("a_draw2", 4, 138, 1, ("The motor should draw the springs.", "Calculated: about 60 seconds, shown much faster.")),
        ("b_shot2", 6, 136, 1, ("The springs should throw the dart on its line.", "Calculated: 7.2 m/s, shown in slow motion.")),
        ("c_flight2", 2, 116, 1, ("By our sums the dart flies 4.8 m", "in 0.9 seconds, shown in slow motion.")),
        ("d_righting2", 2, 141, 1, ("If it lands on its back,", "a leg and both drill arms should turn it upright.")),
        ("e_drills2", 2, 141, 1, ("Two drills should swing down and dig in.", "Calculated: 9 to 15 seconds, if the soil lets them in. Shown faster.")),
        ("f_pull2", 3, 139, 1, ("Drilled all the way in, it would hold about 38 N.", "Calculated for settled soil. Most likely it stops far earlier. Never tested.")),
        ("g_home3", 8, 182, 1, ("The drills should turn back and the line pull it home.", "Calculated: about 40 seconds from 2 m away, shown faster."))]
# films that are not in this cut yet: their two lines of text, used the same way (first frame, frames, slower/faster, lines)
MORE = {"o_scoop_cut": (0, 144, 1, ("In our sum the scoop digs deeper the harder the line pulls.", "Simulated, dry sand only, not tested.")),
        "p_drill_cut": (0, 144, 1, ("If the drills turn in, a whole wedge of soil has to give way.", "Calculated, a good case: 6 to 21 of 100 freshly dug beds. Not tested.")),
        "r_two_grounds": (0, 192, 1, ("The same dart on two grounds: in loose soil it goes in, in settled soil it stops near the top.", "By the kinder of our two sums. By the other it stops in loose soil too. Not tested."))}
END, FADE, TOTAL = 112, 9, 1584; END_TEXT = ("GrappStar", "Computer pictures. Nothing has been fired, nothing tested in soil.")
MISS = [c[0] for c in CUTS if not os.path.exists(os.path.join(MEDIA, c[0]) if c[0].endswith(".jpg") else os.path.join(MEDIA, "film", c[0] + ".mp4"))]
if MISS: sys.exit("not joined yet: " + ", ".join(MISS) + ". The old film stays as it is.")
font = lambda s: ImageFont.load_default(size=s)


def pace():
    """the cuts are shortened or lengthened together so that everything is exactly 66 s"""
    want = TOTAL - END + FADE * len(CUTS); have = sum(c[2] for c in CUTS); k = want / have; n = [int(round(c[2] * k)) for c in CUTS]; n[-1] += want - sum(n); return n


def words(lines, fn, W=1920, H=1080):
    """small white text at the bottom left on a soft shade"""
    A = Image.new("L", (W, H), 0); g = ImageDraw.Draw(A); f, y = font(40), H - 74 - 54 * len(lines)
    for i, t in enumerate(lines): g.text((72, y + 54 * i), t, font=f, fill=255)
    w = max([g.textlength(t, font=f) for t in lines] or [0]); yy, xx = np.mgrid[0:H, 0:W]; s = np.clip(1 - np.maximum(0, xx - 72 - w * 0.8) / 420, 0, 1) * np.clip((yy - (y - 150)) / 190.0, 0, 1) if lines else np.zeros((H, W)); s = s * s * (3 - 2 * s) * 0.52
    halo = np.asarray(A.filter(ImageFilter.GaussianBlur(7)), float) / 255; t = np.asarray(A, float) / 255; a = 1 - (1 - np.maximum(s, 0.55 * halo)) * (1 - t); rgb = np.repeat((np.where(a > 0, t / np.maximum(a, 1e-6), 0) * 255)[..., None], 3, 2); Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(fn)


def push(src, d, n, dark=False):
    """a slow push into a still picture"""
    im = Image.open(src).convert("RGB"); W, H = im.size; os.makedirs(d); T = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); g = ImageDraw.Draw(T)
    if dark:
        for t, f, y in ((END_TEXT[0], font(96), 440), (END_TEXT[1], font(42), 580)): g.text(((1920 - g.textlength(t, font=f)) / 2, y), t, font=f, fill=(255, 255, 255, 255))
    for i in range(n):
        z = 1 + 0.06 * i / n; bw, bh = W / z, H / z; b = im.resize((1920, 1080), Image.LANCZOS, box=((W - bw) * 0.5, (H - bh) * 0.55, (W - bw) * 0.5 + bw, (H - bh) * 0.55 + bh))
        if dark: u = min(1.0, max(0.0, (i - 6) / 14)); b = Image.fromarray((np.asarray(b, np.float32) * (1 - 0.72 * u)).astype(np.uint8)); t = T.copy(); t.putalpha(T.getchannel("A").point(lambda v: int(v * u))); b.paste(t, (0, 0), t)
        b.save(f"{d}/{i:04d}.jpg", quality=95)


def frames(p): return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip().strip(","))


def main():
    N = pace(); have = {}
    for c, n in zip(CUTS, N):
        if c[0].endswith(".jpg"): continue
        p = os.path.join(MEDIA, "film", c[0] + ".mp4")
        if not os.path.exists(p): sys.exit(f"{p} is not there yet")
        k = frames(p); have[c[0]] = (max(0, min(c[1], k - n)), k)
        if k < n: sys.exit(f"{c[0]} has only {k} frames, {n} are needed")
    with tempfile.TemporaryDirectory() as d:
        a = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]; q = []
        for i, (c, n) in enumerate(zip(CUTS, N)):
            if c[0].endswith(".jpg"): push(os.path.join(MEDIA, c[0]), f"{d}/p{i}", n); a += ["-framerate", str(FPS), "-i", f"{d}/p{i}/%04d.jpg"]; s = 0
            else: a += ["-i", os.path.join(MEDIA, "film", c[0] + ".mp4")]; s = have[c[0]][0]
            q.append(f"[{i}:v]trim=start_frame={s}:end_frame={s + n},setpts=PTS-STARTPTS,fps={FPS},scale=1920:1080,setsar=1,format=yuv420p[r{i}]")
        push(os.path.join(MEDIA, "launcher.jpg"), f"{d}/end", END, True); m = len(CUTS); a += ["-framerate", str(FPS), "-i", f"{d}/end/%04d.jpg"]; q.append(f"[{m}:v]setpts=PTS-STARTPTS,fps={FPS},setsar=1,format=yuv420p,settb=1/{FPS}[v{m}]"); k = m + 1
        for i, (c, n) in enumerate(zip(CUTS, N)):
            if not c[4]: q.append(f"[r{i}]settb=1/{FPS}[v{i}]"); continue
            words(c[4], f"{d}/t{i}.png"); L = n / FPS; a += ["-loop", "1", "-framerate", str(FPS), "-t", f"{L:.4f}", "-i", f"{d}/t{i}.png"]; q.append(f"[{k}:v]format=rgba,fade=t=in:st=0.45:d=0.35:alpha=1,fade=t=out:st={L - 0.75:.3f}:d=0.35:alpha=1[w{i}];[r{i}][w{i}]overlay=0:0:format=auto,format=yuv420p,settb=1/{FPS}[v{i}]"); k += 1
        at, last = N[0], "v0"
        for i in range(1, m + 1): at -= FADE; q.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE / FPS}:offset={at / FPS:.6f}[x{i}]"); last = f"x{i}"; at += N[i] if i < m else END
        for crf in (19, 21, 23, 25, 27):
            subprocess.run(a + ["-filter_complex", ";".join(q), "-map", f"[{last}]", "-frames:v", str(TOTAL), "-an", "-c:v", "libx264", "-preset", os.environ.get("PRESET", "slow"), "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], check=True)
            if os.path.getsize(OUT) < 15e6: break
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "36", "-i", OUT, "-frames:v", "1", "-q:v", "3", OUT[:-4] + ".jpg"], check=True)
    t = 0; print(OUT, frames(OUT), "frames, crf", crf, os.path.getsize(OUT), "bytes")
    for c, n in zip(CUTS, N): print(f"  {t / FPS:5.1f} s  {c[0]:17s} {' '.join(c[4])}"); t += n - FADE
    print(f"  {t / FPS:5.1f} s  end card")


if __name__ == "__main__": main()
