# Ground eye: what is the ground ahead?

It paints one webcam picture: **soft soil or sand** (orange), **grass**, **stones or hard ground** (red), **unknown** (grey).
On pictures it never trained on, **72 to 91 of 100 pixels are right**. **Its landing spot is not good enough to steer a throw:** on 215 pictures from a walking robot it suggested a spot 3 times, and all 3 were wrong.

| Unseen pictures | how many | pixels right | stones/hard called soft | soft ground found | landing spots that really were soft |
|---|---|---|---|---|---|
| everyday photos (COCO) | 334 | 88 % | 10 % | 79 % | 19 of 26 |
| off-road, from a car (GOOSE) | 300 | 91 % | 3 % | 25 % (hardly any soft there) | 3 of 3 |
| from a walking robot (GOOSE Spot), nearest to our rover | 215 | 79 % | 13 % | 47 % | 0 of 3 |
| building site, from an excavator (GOOSE ALICE) | 192 | 72 % | 19 % | 70 % | 69 of 87 |

Speed here (Xeon 2.3 GHz): 8 ms a picture on 4 cores, 16 ms on 1 core with onnxruntime, 42 ms with OpenCV 4.8 alone. **Not measured on the Jetson, not tried with a real webcam.**

## Try it (Jetson, needs only OpenCV and numpy)

**The network itself (13 MB) is not in this branch.** Fetch it once: `git fetch origin film/render2 && git checkout FETCH_HEAD -- jetson_smart/ground_eye/ground_eye.onnx`

```bash
cd ~/GrappStar/jetson_smart/ground_eye
python3 ground_eye.py --camera 0 --height 0.5 --tilt 10     # q quits, s saves
python3 ground_eye.py --image photo.jpg --out painted.jpg
```

`--height` is the camera above the ground in metres, `--tilt` how far it looks down in degrees. Measure both.
It loads with OpenCV 4.8.0 (the Jetson's version), tried on this computer. It only looks: nothing moves.

## The rule for the landing spot

Flat ground is assumed. Between 3 and 5 m it looks for a disc of 30 cm radius that is at least 3/4 soft, with the network
85 % sure, and no stones or hard ground within 60 cm. Otherwise it says **no good spot** and why.
A low camera sees 3 to 5 m as a thin strip of the picture, so mount it high.

## What it cannot do

- **Dark gravel and dark soil look alike to it.** This is the main mistake ([worst.jpg](results/worst.jpg)).
- "Soft" means *looks like* soil or sand. It does not know how firm the ground is or whether the anchor holds.
- Wet mud from very near is often called hard ground.
- Sand was not measured on its own.
- **The distances were never checked.** For the spot numbers one camera was assumed (0.5 m, 10 degrees, 73 degrees wide), not the real ones.
- The numbers are a little hopeful for the robot and excavator rows: I looked at them once half-way (then added low-view training pictures), and set the spot rule on 90 pictures from the same recordings as those training pictures.

## How it was made

MobileNetV3-Large + LR-ASPP (torchvision, 3.2 million weights, ImageNet start), trained on the processor for about 100 minutes.

| Pictures | used | licence |
|---|---|---|
| [GOOSE](https://goose-dataset.de) 2D, German off-road | 1300 train, 300 test | CC BY-SA 4.0 |
| GOOSE-Ex, excavator and walking robot | 510 train, 90 for the spot rule, 407 test | CC BY-SA 4.0 |
| [COCO](https://cocodataset.org) photos with [COCO-Stuff](https://github.com/nightrome/cocostuff) marks, only photos licensed CC BY, CC BY-SA, no known restrictions or US government | 1400 train, 334 test | marks CC BY 4.0, each photo its own ([ids](coco_train_ids.txt)) |

The test pictures are other recordings than the training pictures (some places are the same on other days).
No data set is in this folder. The weights come from share-alike pictures: treat them as CC BY-SA 4.0.
The pictures in `results/` are from GOOSE (CC BY-SA 4.0), made smaller and painted over.

Full numbers with confusion tables (percent, row = truth): [numbers.json](results/numbers.json), [by robot](results/numbers_by_robot.json). 12 pictures drawn by chance: [examples.jpg](results/examples.jpg).

## Make it better: your own 300 pictures

This is what would help most. Phone or webcam, from the height and tilt the rover's camera will have:

- 100 of soft ground (dug beds, sand pit, bare wet and dry soil), 100 of stones, gravel, paving and packed paths (**also dark and wet**), 60 of grass, 40 of other things (walls, legs, sky, tools).
- Sun and cloud, morning and evening, several places. Keep 60 of the pictures (other places) only for testing.

Mark them (roughly one hour if you draw one to three big areas each; a guess, and the marking window was not tried here):

```bash
python3 label.py photos mine          # click corners, 1 soft, 2 grass, 3 stones/hard, 4 other, n next
```

Fine-tune on a computer with `pip install torch torchvision onnx` (about 30 minutes on a processor):

```bash
python3 train.py --resume weights_half.pt --lr 1e-3 --data mine --minutes 30 --out mine.pt
python3 export.py mine.pt ground_eye.onnx
python3 evaluate.py --model ground_eye.onnx --set mine=mine_test --out my_results
```

With only your own pictures it can forget the rest; fetch some of the public ones again and add them to `--data`
(`fetch_goose.py`, `fetch_coco.py`; they need `numpy pillow`).
