#!/bin/bash
# all pictures, about 10 minutes on 4 cores.  ./pictures.sh cache_folder work_folder
cd "$(dirname "$0")"; B=~/bvenv/bin/python; P=~/venv/bin/python
$P cut.py $1
$B render.py $1 $2 whole setting pull section exploded back1 back2 back3 back4 step1 step2 step3 step4 step5 step6
$P - $2 <<'PY'
import sys; from PIL import Image; D = sys.argv[1] + "/"
def sheet(names, cols, w, h, out):
    r = -(-len(names)//cols); W = Image.new("RGB", (cols*w + (cols - 1)*8, r*h + (r - 1)*8), "white")
    for i, n in enumerate(names): W.paste(Image.open(D + n + ".jpg").resize((w, h)), ((i % cols)*(w + 8), (i//cols)*(h + 8)))
    W.save("../img/" + out, quality=88)
sheet(["step%d" % i for i in range(1, 7)], 3, 800, 560, "steps.jpg"); sheet(["back%d" % i for i in range(1, 5)], 2, 800, 700, "back.jpg")
for a, b in (("whole", "set_on_robot"), ("setting", "setting"), ("pull", "pull"), ("section", "cut_open"), ("exploded", "exploded")): Image.open(D + a + ".jpg").save("../img/" + b + ".jpg", quality=88)
PY
