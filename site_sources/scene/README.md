# The film scene

One WebGL picture that plays the whole mission of GrappStar, driven by scrolling, and two close-ups that can be turned and
taken apart. No build step, no network: everything it needs is in this folder.

## Use it

```html
<canvas id="film"></canvas>
<script type="module">
  import { createStage } from './scene/stage.js';
  const canvas = document.getElementById('film');
  canvas.addEventListener('stageerror', e => showPictures(e.detail));   // no WebGL or a file missing
  try {
    const stage = await createStage(canvas, {
      onProgress: p => bar.style.width = p * 100 + '%',                 // 0 to 1, by bytes loaded
      onLabel: list => drawLabels(list),                                // every frame where a label moved
      onFrame: f => needle(f.pull),                                     // every frame of the film: place, pull in the rope, the shot
      early: true,                                                      // comes back as soon as the dart and the field can be shown
      theme: 'day',                                                     // 'day' (field) or 'studio' (dark, softboxes)
    });
    stage.setScroll(0, 0);
  } catch (e) { showPictures(e); }
</script>
```

The canvas takes the size of its CSS box (give it width and height in CSS, for example a sticky 100vw x 100svh).

## What comes back

| | |
|---|---|
| `chapters` | `[{id, title}]`, nine chapters: `hero, load, draw, shot, flight, landing, drill, pull, home` |
| `setScroll(i, t)` | chapter `i`, place `t` from 0 to 1 in it. Call it on every scroll event, the scene smooths the motion itself |
| `play(i)` | plays that chapter by itself, once, with its own timing. `setScroll` stops it. Returns a Promise that ends with it |
| `mode(m)` | `'mission'`, `'dart'` or `'launcher'`. The last two show the object alone on a dark table, free to turn |
| `explode(x)` | 0 together, 1 taken apart (only in `dart` and `launcher`) |
| `orbit(on)` | mouse and finger may turn the object (only in `dart` and `launcher`). Off: the page scrolls as normal |
| `highlight(id)` | lights one part, dims the others. `null` ends it |
| `pick(x, y)` | id of the part under this point (CSS pixels on the canvas) or `null` (only in `dart` and `launcher`) |
| `whole` | with `early: true`: Promise that ends when the launcher is there too. Until then `setScroll` stays in the first picture, show a finished picture for later chapters |
| `parts()` | `[{id, name, what}]` of the present mode, in plain words |
| `ground(k)` | what the dart drills into in the chapter `drill`: `'dug'` (a freshly dug bed, bare, the drills go all the way in) or `'settled'` (only the points go in, the dart stands on its drills). All other chapters show the dug bed |
| `still(i, n)` | Promise of a finished still picture of that chapter, drawn on the canvas out of `n` exposures (48 if left out). `still(-1)` finishes the picture that is there now. For pictures and for `prefers-reduced-motion` |
| `room(list)` | says which part of the canvas is free of text: `[[x0, y0, x1, y1], ...]` in CSS pixels, one box for the first chapter, one for the later ones, one for the moments without words and one for the very last picture (when the words of each chapter are there stands under `TEXT` in `src/film.js`). What a chapter is about then stays inside its box: the picture moves sideways and the camera steps back. Call it again after every change of the layout. Left out or `null`: the whole canvas. The close-ups always use the whole canvas |
| `resize()` | after a change of the canvas box (a ResizeObserver also does it) |
| `dispose()` | frees everything |

`onLabel` gets `[{id, text, x, y, visible}]`, x and y in CSS pixels from the canvas' top left corner, and as a second value `true`
at a cut to another picture (the old names should go at once). Draw them as HTML.

`onFrame` gets `{s, bang, t, pull, dig}`: place in the film (chapter + part), seconds since the shot was set off (or nothing),
second of the mission, pull in the rope in newtons, and how hard the wheels dig (0 to 1).

**The shot runs by itself.** When the scroll passes 3.60 (`BANG` in `src/film.js`) a clock of 1.2 seconds takes over: a quarter of
a second of quiet, the last tooth, the blow, the dart leaves. Scrolling back before that point sets it again.

With `prefers-reduced-motion` the scene shows one still for each chapter and does not move by itself. The two close-ups can still
be turned by hand.
If WebGL2 is missing, `createStage` throws and the canvas fires `stageerror`. If the graphics card drops the picture later, the
canvas fires `stagelost`, and `stagerestored` when it is back.

More options: `quality` (0 to 3) and `dpr` hold one quality step, otherwise the scene measures its own frame time and picks one.
`reducedMotion: true` asks for stills. `wheelZoom: true` lets the wheel zoom without the Ctrl key.
The scene sleeps while it is off screen or the tab is hidden.

## What is true in it and what is set dressing

True: every printed part is the real mesh, every joint turns the real way, and the whole course (draw, shot, flight, landing,
drills, pull, way home) is one run of the project's own simulation with three springs, to scale. It is **calculated**. Nothing
of this version has been fired or tested in soil yet, and text beside the scene has to say so.

- **The rover is a stand-in**, drawn by us so that one sees what the launcher sits on. It is not a rover we have or build. It wears
  a name tag in the film. That its wheels spin and dig in is acted, its way up the slope is the 2.6 m of the simulation.
- In the pull chapter the whole field is tilted by 15 degrees. The needle shows 17 newtons, the pull a 20 kg rover on that slope needs
  when its wheels alone manage 10 degrees (the sum of the "Try it" page). The simulation itself pulls on flat ground; only its
  timing is used.
- The white lines and posts at 1, 2, 3 and 4 metres are ours, measured from the launcher.
- The draw takes about a minute (24 small pulls). The film shows it as a time lapse.
- The flight is in slow motion. The shot itself runs at the calculated speed, once.
- The blow of the camera, the shiver of the springs and the dust are added by hand. The sounds are made by `tools/sound.py`, not recorded.
- The run in the film: rail at 34 degrees, 7.3 m/s, first touch 4.9 m away, rest 5.0 m away. The 4.8 m in the texts is
  the calculated flight at the normal speed. This throw is a little faster than the normal 7.2 m/s and so goes a little further.
- The film shows a landing on the back, so that the turning leg has something to do: the leg throws the dart over and a drill
  arm rolls the last bit. That is the rarer case (3 of 24 throws in the search). Mostly the dart ends on a side, and then a
  drill arm alone rolls it upright.
- Near side of the launcher taken away: that is a cut for the look at the gears, the orange hatched faces are cut faces.
  In the chapter with the gap the motor side goes too (`f.side`), so that nothing stands in front of the big gear.
- The fine white line on the big gear is drawn in. It runs along the 133 degrees where the front half of the rim has no teeth
  for the sled. The back half has teeth all round for the small gear, that is why one sees teeth behind the line.
- Electronic boards are dressed up by hand inside the right outlines: chips and plugs are roughly right, not exact.
- Soil, stones, grass, dust and chips are decoration. They follow the motion, they do not act on it.
- The loose rope is smoothed a little.

## Make the data again

`data/` comes out of `tools/`. Nothing there writes into the project's own output folders.

1. `tools/landing.py` throws the dart many times and lets the landing simulation run (a scratch folder)
2. `tools/pick_leg.py` takes one of those runs, `tools/mission.py` makes the whole mission round it
3. `tools/launcher_items.py` lists the screws and inserts (about 2 minutes)
4. `tools/make.sh` exports the meshes (launcher: `docs/media/src/data/final`, the same shapes as in the films; dart:
   `kedge/out37`), works out how dark every corner is, thins the far and shadow versions and packs all into `data/`: `scene.json` (list), `scene.bin` (dart
   and mission, loaded first) and `launcher.bin` (loaded after it). It takes
   about 3 minutes and needs nothing from outside the project but five Python packages (named in the script)

The results of steps 2 and 3 lie in `tools/data/` (`mission.json.gz`, `items.json`). **After a change of the parts' shapes step 4
is enough.** Steps 1 and 2 are for a new speed or landing, step 3 for screws in new places.

What each shot has to show is the list `see` in `src/film.js`: place, what (dart, launcher, gears, winch ...) and how much of the box it fills.
Colours and materials are in `tools/looks.py` (the same as in the rendered pictures of `docs/media`), names and texts of the parts in `src/pieces.js`, cameras in `src/film.js`.
`demo.html` shows the scene alone, with buttons and the frame time.
