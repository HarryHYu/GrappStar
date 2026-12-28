"""What is written on tr1_dive: only whose pictures they are, in the same place and size as on the photos of Spirit"""
from over_end import show
from over_spirit import credit
SHOTS = ["tr1_dive"]


def tr1_dive(t, im, m):
    a = show(t, 1.35, 2.85, 0.15, 0.12); return credit(im, "Pictures: NASA; Copernicus Sentinel-2 (EOX); © State of New South Wales (Spatial Services)", a) if a > 0 else im
