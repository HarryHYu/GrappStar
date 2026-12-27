"""What is written on the pictures of film_wall.py"""
from PIL import Image
from over_end import write, show
SHOTS = ["en6_wall"]


def en6_wall(t, im, m):
    if t >= 10.4: im = Image.new("RGB", im.size, (0, 0, 0))
    return write(im, [(0.69, 0.095, "1 hour 48 minutes later", 60, True, show(t, 0.10, 2.6), "mm"), (0.70, 0.105, "Right on time.", 76, True, show(t, 8.55, 11.92, 0.2, 0.12), "mm")], 0.0)
