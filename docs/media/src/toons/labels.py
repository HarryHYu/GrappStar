"""labels on the build picture; stops if two labels, or a label and a part it does not belong to, lie on each other"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size; P = json.load(open("out/labels.json")); F = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", int(H * .034)); f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", int(H * .026))
L = [("righting_leg", (0.55, 0.42), "Leg", "flips it the right way up", (0.70, 0.095)), ("xiao", (0.5, 0.5), "Brain and radio", "runs it, talks to the rover", (0.885, 0.40)), ("drill_leg_R_auger", (0.75, 0.6), "Two drills", "one on each side, dig it in", (0.80, 0.88)), ("nose", (0.35, 0.75), "Soft nose", "takes the landing", (0.22, 0.88)), ("camera", (0.5, 0.75), "Camera", "looks out of the nose", (0.50, 0.93))]
d = ImageDraw.Draw(im, "RGBA"); boxes = []
for k, (a, b), t, s, (x, y) in L:
    q = P[k]; px, py = (q[2] + a * (q[4] - q[2])) * W, (q[3] + b * (q[5] - q[3])) * H; cx, cy = x * W, y * H; w = max(d.textlength(t, font=F), d.textlength(s, font=f)) / 2 + 22; h = H * .043; B = (cx - w, cy - h, cx + w, cy + h); boxes.append((k, B)); ex, ey = min(max(px, B[0] + 20), B[2] - 20), (B[3] if py > cy else B[1])
    d.line([(px, py), (ex, ey)], fill=(255, 255, 255, 235), width=3); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(255, 106, 19, 255), outline=(255, 255, 255, 255), width=2); d.rounded_rectangle(B, 12, fill=(12, 14, 18, 215), outline=(255, 255, 255, 90), width=2); d.text((cx, cy - h * .42), t, font=F, fill="white", anchor="mm"); d.text((cx, cy + h * .45), s, font=f, fill=(205, 210, 216), anchor="mm")
over = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]; bad = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if over(a[1], b[1])] + [(a[0], "over part " + k) for a in boxes for k, q in P.items() if over(a[1], (q[2] * W, q[3] * H, q[4] * W, q[5] * H))] + [(k, "outside") for k, b in boxes if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H]
print("overlaps:", bad or "none"); im.save(sys.argv[2], quality=93)
