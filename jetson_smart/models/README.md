# The small model that looks for people and animals

`yolox_nano.onnx`, 3.7 MB, 416 x 416, from the YOLOX project, release 0.1.1rc0, Apache 2.0 licence (`YOLOX_LICENSE.txt`):
https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx
SHA-256 `c789161ed43c8269fcd4e67c67eeeb4e80c622da2eb296a20bc6007bd18a0b7d`. The program checks it and refuses to suggest anything without it.
It was trained by its makers on the COCO photos (80 kinds of things). It runs in plain OpenCV, no other package is needed.
