"""What is written on ea9b_home (film_home.py), and its times and camera. Needs no Blender."""
from over_launch import text, seen
SHOTS = ["ea9b_home"]
CLICK = 5.55
# second, camera place, what it looks at (metres: x from the rover's main shaft forward, y from its middle, z above the ground), lens
CAM = ((0.0, (1.45, -2.45, 0.80), (0.42, 0.0, 0.22), 32), (1.7, (1.15, -2.15, 0.80), (0.14, 0.0, 0.30), 33), (3.0, (0.85, -1.80, 0.72), (0.02, 0.05, 0.38), 35),
       (4.5, (0.65, -1.80, 0.95), (-0.08, 0.05, 0.50), 36), (6.5, (0.75, -2.35, 1.10), (-0.36, 0.05, 0.36), 36))


def ea9b_home(t, im, m): return text(im, "Ready for the next one.", 0.045, 0.105, 62, seen(t, 4.35, 7.0))
