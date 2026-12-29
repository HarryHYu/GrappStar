# The toy rover of the classroom set

- **What lies here:** a page that shows the set's rover going together in five steps, then lets one pull the line high or low with each of the three anchors before anything is printed. Made with the kit in `../explore/`. **State:** draft, not online.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click.

Shapes and texts come from `testkit/classroom` (branch `film/render18`). Nothing is printed or tried.
"Try it" knows only what the set's sheet says: the back lifts at about 20 g with the high line and above 150 g with the low one, by our sums. How much each anchor holds is not known; only the order plate, screw, peg is expected, so the slider shows no grams and the three anchors give way at made-up slider places in that order (`trial` in `machine.json`). The sand is drawn level with the table.
`ar/toy_rover.usdz` / `.glb`: true size. Not tried on a real phone.

## New parts

One run, nothing else to edit as long as the file and part names stay (`src/try.js` in the kit reads the line guides, axle and drum from `make.py`):

```
PY=<python with numpy meshoptimizer usd-core manifold3d trimesh scipy lxml networkx> sh build.sh <testkit/classroom>
```
