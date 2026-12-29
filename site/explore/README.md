# GrappStar in 3D

- **What lies here:** one page on which a visitor turns the machine, takes it apart, taps a part for its name, and sees in six steps how it is meant to work. Also the kit that makes the same page for another machine. **State:** draft, not online.
- **What is old:** nothing here.
- **Where to begin:** open `index.html` with a double click. It asks nothing from outside and needs a browser of 2023 or later.

The model is our own part files (dart `kedge/out37`, launcher `docs/media/src/data`) as the film assembles them, thinned to about 126,000 triangles.
The main computer is a plain block of our own, not the maker's model. Numbers come from `docs/NUMBERS.md`. Nothing has been thrown, drilled or pulled yet, and the page says so.
The movements in "how it works" are simplified and the throwing distance is shortened.

## Feed a new machine (ten lines)

1. Make a folder, say `site/explore-blade/`, with a folder `stl/` in it: one `.stl` per piece, in millimetres, z up, all in one common frame.
2. Copy `machine.json`. Set `name`, `description`, `hint`, `note`; set `how` to `false` (the six steps are GrappStar's own, written in `src/main.js`).
3. `parts`, one line each: `key`, `name`, `detail`, `text`, `pieces` (file names without `.stl`, `*` at the end takes all that begin so), `group`, `colour`.
4. `colour` is a name from `src/common.py` (`ppacf`, `pla_blue`, `pla_grey`, `zinc` ...) or your own under `"colours": {"x": ["#aabbcc", metal, roughness]}`.
5. `groups`: each spreads from its own middle. `spread` = how far along x, y, z (0.6 is calm), `lift` = the whole group moved as it opens.
6. One part more: `"shift": [x, y, z]` adds to its way, `"off": [x, y, z]` sets its whole way. `views` are the buttons (`group`, `camera`, `names` = up to 12 keys). Step by step with Next: a view with `"steps": true` and a `steps` list, as in `../explore_desk/machine.json`.
7. `ar`: the files for a real table (`file`, `group` or none for all, `thin` = 1 fine to 4 rough).
8. `python site/explore/src/build.py DIR/machine.json DIR/stl` (needs numpy, meshoptimizer) writes `index.html` and `model.js`; copy `app.js` and `LICENSE_three.txt` beside them.
9. `python site/explore/src/ar.py DIR/machine.json DIR/stl` (also usd-core) writes `ar/` and checks the `.usdz` against Apple's rules.
10. `node site/explore/src/poster.js DIR` (the picture shown while loading), then if wanted `node site/explore/src/loop.js DIR`.

## GrappStar's own models

```
<python with bpy, the film's environment>  site/explore/src/export.py /tmp/machine.npz     # about a minute
python site/explore/src/build.py site/explore/machine.json /tmp/machine.npz               # -> model.js, index.html (from src/page.html)
python site/explore/src/ar.py    site/explore/machine.json /tmp/machine.npz               # -> ar/
node site/explore/src/poster.js site/explore && node site/explore/src/loop.js site/explore
npm i three@0.188.0 esbuild && npx esbuild site/explore/src/main.js --bundle --minify --format=iife --outfile=site/explore/app.js    # only if main.js changed
```

## Pull low

`pull_low.html` is one file on its own (563 kB, works offline): drag the height of the rope and see when a stuck rover tips over, and how many of 100 get out. Calculated from guesses. Numbers: `docs/report/paper/where_it_helps/rope_rule/ROPE_RULE.md` and `target/target_now.txt`.
To put it inside another page: `<iframe src="explore/pull_low.html" title="Pull low" style="width:100%;height:860px;border:0"></iframe>`.
Make it again: `python site/explore/src/pull_low.py <folder with node_modules: three, esbuild>` (from `src/pull_low.js` and `src/pull_low.page.html`).

## Fast first touch, and "How does it work?"

`build.py` writes a light model into `model.js` (16,000 triangles, no small screws; it lies inside the page online) and the rest into `model_full.js`: only the points not sent yet, and the full corners. The view and every part's size are the same for both, so nothing jumps. Reflections come with the full model.
Measured at 4x slower processor and slow 4G in a test browser: first useful touch 7.2 s before, 3.0 s now; full model 8.2 s. Not measured on a real phone.
The button "How does it work?" plays six steps on the model (stuck, aim, throw, drill in, pull, home), marked as computer animation, nothing tested.

## For somebody with a phone and one minute

One finger turns, two move and zoom, a double tap goes back to the start view. Each page says what to do first in a few words. The rover page has "Take it apart". Each page has a picture for chats (`share.jpg`, `share_pull_low.jpg`; 1200 x 630); `for_site.py` copies them as far as the website's limit of 249 files allows.

## Three pages and the website

A row at the top leads from each page to the other two (`row` in `machine.json`, `src/models.json`, `src/thumbs/`).
`python site/explore/src/for_site.py <website folder>` writes the copy that lies online: no AR files (so no button), a way back home.
On a slow phone: the shapes are prepared in slices, a moving step rests after three runs, slow drawing lowers the resolution, leaving a page frees WebGL.

`python site/explore/src/slim.py <website>/site` (run last) makes the website's films and pictures lighter without a visible change; a second run does nothing. `src/SIZES.md` lists every file of the website by size.

## On a real table, and when it goes online

- `ar/grappstar.usdz` / `.glb`: launcher with dart, 50 × 41 × 34 cm. `ar/grappstar_dart.usdz` / `.glb`: the dart, 160 mm body (173 mm with the rope end). **Not yet tried on a real phone.**
- The button "On your table" shows on iPhone and iPad, and on Android only when the page comes by https. A computer shows none.
- The server must send `.usdz` as `model/vnd.usdz+zip` and `.glb` as `model/gltf-binary`, and should compress `.js` (946 kB then, 1.7 MB without).
- Measured in a browser slowed to 3G (1.6 Mbit/s): title at 0.3 s, picture at 1.1 s, model ready at 7 s (22 s at 400 kbit/s).

`app.js` contains [three.js](https://threejs.org) (MIT licence, `LICENSE_three.txt`).
