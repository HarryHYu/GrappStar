# The ground study

**[paper.pdf](paper.pdf), 3 pages: can a webcam tell a small rover where the ground is soft? It can paint the ground, but not yet pick a landing spot.** On a walking robot's pictures 79 of 100 points were right, 35 pictures had a good spot by the people's marks, and the network found none.

[PLAN.md](PLAN.md) was committed before the three new measurements (not before the network's first scores). The network and its programs: `jetson_smart/ground_eye/`.

```bash
python3 measure.py spots ...      # -> spots.json    (what each command needs: top of measure.py)
python3 measure.py squares ...    # -> compare.json  (needs jetson_smart/ground_scanner of commit b86e68320)
python3 measure.py curve ...      # -> curve.json    (needs the networks of the shorter training runs, not kept)
python3 paper.py && node make.js  # the note and the PDF
```

No photo set and no network is in this folder. The pictures in `confusion.jpg` are from GOOSE-Ex, CC BY-SA 4.0.
