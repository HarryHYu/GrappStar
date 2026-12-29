# The toy rover teaches

- **What lies here:** one page (`index.html`, 0.7 MB, works offline) on which a pupil taps the set's parts together, pushes an anchor into sand, threads the high bar and then the low one, and turns the winch with a thumb: it tips, then it pulls. **State:** draft.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click.

Shapes and sizes come from `testkit/classroom/make.py`, texts and grams from that folder's README and sheet. The grams are by the set's sums (30 g high, 190 g low; anchors 110, 55, 35 g), half or double would not surprise. Nothing is printed or tried, and the page says so.
`files/` holds copies of the school print plate and the lesson sheet (the two links at the end). `ar/` is the rover in true size; not tried on a real phone.

## New parts

```
PY=<python with numpy meshoptimizer usd-core manifold3d trimesh scipy lxml networkx> sh build.sh <testkit/classroom> <folder with node_modules>
```
`teach.js` and `teach.page.html` are the page. If the sheet's numbers or the order of building change, they are at the top of `teach.js`.
