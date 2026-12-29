# The labelled photo sets

`sh fetch_sets.sh WORK` gets them and checks them against `checksums.txt`. No photo of them is in this project.

| set | licence | size | used for | what its labels call ground |
|---|---|---|---|---|
| COCO-Stuff + COCO train2017 photos (free-licence ones) | labels CC BY 4.0, photos CC BY / BY-SA / free | labels 1.4 GB | teaching | dirt, sand, grass, gravel, rock, pavement, road, floor |
| COCO val2017, same labels | same | | even photos: setting numbers; odd: counting | same |
| GOOSE 2D validation (goose-dataset.de), German off road from a car | CC BY-SA 4.0 | 2.9 GB | teaching; two drives for setting numbers | soil, gravel, rock, cobble, asphalt, low and high grass. **No sand.** |
| GOOSE-Ex 2D validation, from an excavator and a walking robot | CC BY-SA 4.0 | 1.5 GB | **only counting** | the same |

`ground_net.npz` was taught partly on GOOSE (BY-SA): it is shared under CC BY-SA 4.0.

Looked at and not used: AI4Mars (CC0, sand and soil on Mars, but black and white: our judge looks at colour too);
INSA soil images and UNISA off-road (CC BY 4.0, what their labels mean was not checked); Moon sets (grey, no soil kinds).

The start judge `tiny_forest.npz` was taught on COCO train2017 photos with COCO-Stuff labels (CC BY 4.0).
`ground_features.onnx` is the beginning of YOLOX-nano (Apache 2.0, `../models/README.md`).
