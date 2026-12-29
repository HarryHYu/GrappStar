# GrappStar in 3D

- **What lies here:** one page on which a visitor turns the machine, takes it apart, taps a part for its name, and sees in six steps how it is meant to work. **State:** draft, not online.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click. It asks nothing from outside and needs a browser of 2023 or later.

The model is our own part files (dart `kedge/out37`, launcher `docs/media/src/data`) as the film assembles them, thinned to about 240,000 triangles.
The main computer is a plain block of our own, not the maker's model. Numbers come from `docs/NUMBERS.md`. Nothing has been thrown, drilled or pulled yet, and the page says so.
The movements in "how it works" are simplified and the throwing distance is shortened.

## Make it again

```
<python with bpy, the film's environment>  site/explore/src/export.py /tmp/machine.npz     # about a minute
<python with numpy and meshoptimizer>      site/explore/src/build.py  /tmp/machine.npz     # -> model.js
npm i three@0.188.0 esbuild && npx esbuild src/main.js --bundle --minify --format=iife --outfile=app.js
```

`src/parts.py` holds the names and sentences. `app.js` contains [three.js](https://threejs.org) (MIT licence, `LICENSE_three.txt`).
