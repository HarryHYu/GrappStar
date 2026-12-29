#!/usr/bin/env python3
"""Mark your own pictures for training: python3 label.py FOLDER_OF_PHOTOS OUT_FOLDER
Draw around an area: click the corners, then press 1 soft soil or sand, 2 grass, 3 stones or hard ground,
4 unknown/other. u undoes, n saves and goes on, s skips, q quits. What you leave unmarked is not counted."""
import glob, os, sys
import numpy as np, cv2
if len(sys.argv) != 3: sys.exit(__doc__)
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
COL = [(0, 200, 255), (60, 200, 60), (60, 60, 230), (160, 160, 160)]
pts = []
def click(ev, x, y, *_):
    if ev == cv2.EVENT_LBUTTONDOWN: pts.append((x, y))
cv2.namedWindow("label"); cv2.setMouseCallback("label", click)
for f in sorted(glob.glob(os.path.join(src, "*"))):
    stem = os.path.splitext(os.path.basename(f))[0]
    if os.path.exists(os.path.join(out, stem + ".png")): continue
    img = cv2.imread(f)
    if img is None: continue
    s = 960 / max(img.shape[:2]); img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    mask = np.full(img.shape[:2], 255, np.uint8); history = []; pts.clear()
    while True:
        view = img.copy()
        for k in range(4): view[mask == k] = (0.5 * view[mask == k] + 0.5 * np.array(COL[k])).astype(np.uint8)
        if pts: cv2.polylines(view, [np.array(pts)], False, (255, 255, 255), 2)
        cv2.imshow("label", view); key = cv2.waitKey(30) & 0xFF
        if key in map(ord, "1234") and len(pts) > 2:
            history.append(mask.copy()); cv2.fillPoly(mask, [np.array(pts)], key - ord("1")); pts.clear()
        elif key == ord("u"):
            if pts: pts.pop()
            elif history: mask = history.pop()
        elif key == ord("n"):
            k = 512 / max(img.shape[:2])
            cv2.imwrite(os.path.join(out, stem + ".jpg"), cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))
            cv2.imwrite(os.path.join(out, stem + ".png"), cv2.resize(mask, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)); break
        elif key == ord("s"): break
        elif key == ord("q"): sys.exit()
