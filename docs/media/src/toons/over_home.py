"""What is written on ea9b_home (film_home.py), and its times and camera. Needs no Blender."""
from over_launch import text, seen
SHOTS = ["ea9b_home"]
CLICK = 5.55
# second, camera place, what it looks at (metres: x from the rover's main shaft forward, y from its middle, z above the ground), lens
CAM = ((0.0, (1.45, -2.75, 0.92), (0.20, 0.0, 0.20), 32), (1.7, (1.05, -2.62, 0.92), (-0.18, 0.0, 0.27), 34), (3.0, (0.80, -2.42, 0.86), (-0.25, 0.0, 0.34), 35),
       (4.5, (0.62, -2.38, 1.05), (-0.29, 0.0, 0.42), 36), (6.5, (0.75, -2.55, 1.15), (-0.36, 0.05, 0.36), 36))


def ea9b_home(t, im, m): return text(im, "Ready for the next one.", 0.045, 0.105, 62, seen(t, 4.35, 7.0))
