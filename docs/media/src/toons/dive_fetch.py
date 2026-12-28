"""Gets the real pictures from above for the dive from the Moon to the field (film_dive.py). Needs no Blender.   python dive_fetch.py
The spot in the middle is not in this project: ~/gs_render/dive/place.json = [longitude, latitude]. The pictures stay there too.
Moon: NASA, LRO WAC mosaic (Moon Trek). Earth from far: NASA Blue Marble (GIBS). Land and coast: Sentinel-2 cloudless 2016 by EOX (Copernicus). Near: aerial pictures of New South Wales (Spatial Services)."""
import json, math, os, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor as Pool
from io import BytesIO
from PIL import Image
D = os.path.join(os.path.expanduser("~"), "gs_render", "dive"); RE = 6378137.0
W0, STEPS, PX = 2600.0, 12, 2400                                      # the smallest square is W0 metres (Mercator) wide, each next one twice as wide
def merc(lo, la): return RE * math.radians(lo), RE * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
def get(u, tries=4):
    for k in range(tries):
        try: return Image.open(BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; generic-client)"}), timeout=60).read())).convert("RGB")
        except Exception as e: err = e
    raise SystemExit("%s\n%s" % (u.split("?")[0], err))
def wms(base, layer, box, px, crs="EPSG:3857", v="1.1.1"): return base + "?" + urllib.parse.urlencode(dict(SERVICE="WMS", REQUEST="GetMap", VERSION=v, LAYERS=layer, STYLES="", SRS=crs, BBOX=",".join("%.3f" % b for b in box), WIDTH=px[0], HEIGHT=px[1], FORMAT="image/jpeg"))
def square(k, x, y):
    w = W0 * 2 ** k; b = (x - w / 2, y - w / 2, x + w / 2, y + w / 2); out = {}
    if k <= 4: out["air"] = "https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/export?" + urllib.parse.urlencode(dict(bbox=",".join("%.3f" % q for q in b), bboxSR=3857, imageSR=3857, size="%d,%d" % (PX, PX), format="jpg", f="image"))
    if 3 <= k <= 9: out["sat"] = wms("https://tiles.maps.eox.at/wms", "s2cloudless_3857", b, (PX, PX))
    if k >= 8: out["far"] = wms("https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi", "BlueMarble_ShadedRelief_Bathymetry", b, (PX, PX))
    return out
def main():
    x, y = merc(*json.load(open(os.path.join(D, "place.json")))); jobs = [("%s_%02d.jpg" % (n, k), u) for k in range(STEPS) for n, u in square(k, x, y).items()]
    jobs.append(("earth.jpg", wms("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi", "BlueMarble_ShadedRelief_Bathymetry", (-180, -90, 180, 90), (4096, 2048), "EPSG:4326")))
    def one(j):
        p = os.path.join(D, j[0])
        if not os.path.exists(p): get(j[1]).save(p, quality=95)
        return j[0]
    with Pool(5) as q: print(" ".join(q.map(one, jobs)))
    p = os.path.join(D, "moon.jpg")
    if not os.path.exists(p):
        z = 3; M = Image.new("RGB", (256 * 2 ** (z + 1), 256 * 2 ** z)); T = [(r, c) for r in range(2 ** z) for c in range(2 ** (z + 1))]
        with Pool(6) as q: [M.paste(im, (c * 256, r * 256)) for (r, c), im in zip(T, q.map(lambda a: get("https://trek.nasa.gov/tiles/Moon/EQ/LRO_WAC_Mosaic_Global_303ppd_v02/1.0.0/default/default028mm/%d/%d/%d.jpg" % (z, *a)), T))]
        M.save(p, quality=95)
if __name__ == "__main__": main()
