"""A film for the top of a page that can run in a circle, out of finished films, no new rendering:   python loop.py [dart|shot] [folder of the films] [folder for the result]
dart: one full turn of the dart, 7 s; the last picture leads into the first by itself.
shot: the end of the shot and the flight, 7 s; the last half second fades into the beginning.
Makes loop_NAME.mp4 (1920 wide, under 4 MB), loop_NAME_small.mp4 (1080 wide, under 1.5 MB) and the first picture of each as jpg."""
import glob, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); N = sys.argv[1] if len(sys.argv) > 1 else "dart"; F = sys.argv[2] if len(sys.argv) > 2 else os.path.abspath(os.path.join(HERE, "..", "film")); O = sys.argv[3] if len(sys.argv) > 3 else F
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]; LEN, X = 168, 12          # frames of the result, frames of the fade
PRE = "setpts=PTS-STARTPTS,fps=24,scale=1920:1080,setsar=1,format=yuv420p"
if N == "dart": IN, G = ["turn_dart"], f"[0:v]{PRE}[l]"
elif N == "shot":
    A, B = 88, LEN + X - 88           # pictures 56 to 143 of the shot, then the flight from its start
    IN = ["b_shot2", "c_flight2"]; G = f"[0:v]trim=start_frame=56:end_frame={56 + A},{PRE}[a];[1:v]trim=start_frame=0:end_frame={B},{PRE}[b];[a][b]concat=n=2:v=1:a=0,fps=24,split[p][q];[p]trim=start_frame={X},setpts=PTS-STARTPTS,settb=1/24,fps=24[m];[q]trim=end_frame={X},setpts=PTS-STARTPTS,settb=1/24,fps=24[s];[m][s]xfade=transition=fade:duration={X / 24}:offset={(LEN - X) / 24}[l]"
else: sys.exit("dart or shot")


def source(n):
    """the parts of the machines have more quality than the finished film: take them if they are there"""
    p = sorted(glob.glob(os.path.join(F, "parts", n + "_[0-9]*.mp4")))
    if not p: return ["-i", os.path.join(F, n + ".mp4")]
    end = -1
    for q in p:
        a, b = (int(v) for v in os.path.basename(q)[len(n) + 1:-4].split("_"))
        if a != end + 1: print("parts of", n, "do not fit together, using the film"); return ["-i", os.path.join(F, n + ".mp4")]
        end = b
    t = os.path.join(O, f".{n}.txt"); open(t, "w").write("".join(f"file '{os.path.abspath(q)}'\n" for q in p)); LISTS.append(t); return ["-f", "concat", "-safe", "0", "-i", t]


LISTS = []; src = [v for n in IN for v in source(n)]
for tail, w, h, most in (("", 1920, 1080, 3.9e6), ("_small", 1080, 608, 1.45e6)):
    out = os.path.join(O, f"loop_{N}{tail}.mp4")
    for crf in (19, 21, 23, 25, 27, 29, 31):
        subprocess.run(FF + src + ["-filter_complex", G + f";[l]scale={w}:{h}:flags=lanczos,setsar=1[o]", "-map", "[o]", "-frames:v", str(LEN), "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
        if os.path.getsize(out) < most: break
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip().strip(","))
    if n != LEN: sys.exit(f"{out}: {n} frames, should be {LEN}")
    subprocess.run(FF + ["-i", out, "-frames:v", "1", "-q:v", "3", out[:-4] + ".jpg"], check=True); print(out, w, h, n, "frames, crf", crf, os.path.getsize(out), "bytes", "" if os.path.getsize(out) < most else "STILL TOO BIG")
for t in LISTS: os.remove(t)
