# GrappStar in 3D

- **What lies here:** one page on which a visitor turns the machine, takes it apart, taps a part for its name, and sees in six steps how it is meant to work. **State:** draft, not online.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click. It asks nothing from outside and needs a browser of 2023 or later.

The model is our own part files (dart `kedge/out37`, launcher `docs/media/src/data`) as the film assembles them, thinned to about 126,000 triangles (under 90 draw calls on a phone).
The main computer is a plain block of our own, not the maker's model. Numbers come from `docs/NUMBERS.md`. Nothing has been thrown, drilled or pulled yet, and the page says so.
The movements in "how it works" are simplified and the throwing distance is shortened.

## For a real table (AR, true size in metres, standing on the floor)

| File | For | What |
|---|---|---|
| `ar/grappstar.usdz` / `.glb` | iPhone / Android | launcher with dart, 50 × 41 × 34 cm |
| `ar/grappstar_dart.usdz` / `.glb` | iPhone / Android | the dart alone, 160 mm body (173 mm with the rope end behind) |

An iPhone opens a `.usdz` straight from a message. Not yet tried on a real phone.
`media/loop.mp4` (6 s, 720 × 720, poster `loop.jpg`) is the page's own loop, turning and coming apart.

## Make it again

```
<python with bpy, the film's environment>  site/explore/src/export.py /tmp/machine.npz     # about a minute
<python with numpy and meshoptimizer>      site/explore/src/build.py  /tmp/machine.npz     # -> model.js
<python with numpy, meshoptimizer and usd-core>  site/explore/src/ar.py /tmp/machine.npz     # -> ar/
npm i three@0.188.0 esbuild && npx esbuild src/main.js --bundle --minify --format=iife --outfile=app.js
```

The loop is 144 pictures of `GS.loopFrame(i / 144)` in a 720 × 720 window, put together with ffmpeg at 24 a second.
`src/parts.py` holds the names and sentences. `app.js` contains [three.js](https://threejs.org) (MIT licence, `LICENSE_three.txt`).
