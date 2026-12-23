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
| `parts()` | `[{id, name, what}]` of the present mode, in plain words |
| `still(i)` | Promise of a finished still picture of that chapter (soft light, many samples) drawn on the canvas. For pictures and for `prefers-reduced-motion` |
| `resize()` | after a change of the canvas box (a ResizeObserver also does it) |
| `dispose()` | frees everything |

`onLabel` gets `[{id, text, x, y, visible}]`, x and y in CSS pixels from the canvas' top left corner. Draw them as HTML.

With `prefers-reduced-motion` the scene shows one still for each chapter and does not move.
If WebGL2 is missing, `createStage` throws and the canvas fires `stageerror`. If the graphics card drops the picture later, the canvas fires `stagelost`, and `stagerestored` when it is back.
