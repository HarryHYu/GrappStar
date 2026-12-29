# The desk model, step by step

- **What lies here:** a page that shows the 13 parts of the desk model going together in the eight steps of its sheet (the new part glows and slides into place), and the model to turn, pull apart and tap. Made with the kit in `../explore/`. **State:** draft, not online.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click.

Shapes and texts come from `testkit/desk_model` (branch `film/render18`). Nothing of the model is printed yet, its catches are untested, and the page says so.
`ar/desk_model.usdz` / `.glb`: true size, 136 x 69 x 120 mm. Not tried on a real phone. Words and hosting as in `../explore/README.md`.

## Make it again

`machine.json` holds the parts, the steps (what moves, from where, camera) and the views.

```
<python with manifold3d, trimesh, numpy, scipy, lxml, networkx> make_stl.py <testkit/desk_model> /tmp/desk_stl
python ../explore/src/build.py machine.json /tmp/desk_stl      # -> model.js, index.html
python ../explore/src/ar.py    machine.json /tmp/desk_stl      # -> ar/
cp ../explore/app.js ../explore/LICENSE_three.txt .
node ../explore/src/poster.js .
```
