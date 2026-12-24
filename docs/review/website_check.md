# The website as strangers meet it

23 December 2026 (UTC). Measured with Playwright's Chromium against a local server with gzip. Simulated phone 390 x 844, processor slowed 4 times. "Fast 4G" = 8.1 Mbit/s, 165 ms. "Slow 3G" = 0.4 Mbit/s, 2 s. No real phone and no real host was used. No Safari or Firefox.

## Before and after

"Usable" = the largest thing of the first screen is there and the menu works. "In all" = everything that loads although nobody scrolled.

| Page | Fast 4G usable, before | after | In all MB, before | after | Slow 3G usable s, before / after | Jump on slow 3G, before | after |
|---|---|---|---|---|---|---|---|
| index | 1.2 s, 7 files, 0.33 MB | 1.0 s, 7 files, 0.31 MB | 4.2 | **4.2** | 8 / 8 | 0.72 | **0.01** |
| dart | 1.2 s, 9 files, 0.34 MB | 0.9 s, 8 files, 0.25 MB | 4.7 | **4.7** | 8 / 8 | 0.00 | **0.00** |
| launcher | 1.1 s, 9 files, 0.49 MB | 1.1 s, 8 files, 0.48 MB | 4.9 | **1.0** | 16 / 15 | 0.68 | **0.01** |
| films | 1.7 s, 9 files, 0.68 MB | 1.4 s, 9 files, 0.68 MB | 2.5 | **2.5** | 19 / 19 | 0.00 | **0.00** |
| proof | 1.1 s, 8 files, 0.39 MB | 1.0 s, 8 files, 0.39 MB | 0.8 | **0.8** | 10 / 10 | 0.68 | **0.03** |
| why | 1.2 s, 7 files, 0.34 MB | 1.1 s, 7 files, 0.34 MB | 0.3 | **0.4** | 9 / 9 | 0.68 | **0.01** |
| build | 0.9 s, 7 files, 0.32 MB | 0.9 s, 7 files, 0.26 MB | 0.9 | **0.9** | 8 / 8 | 0.66 | **0.00** |
| next | 1.1 s, 7 files, 0.34 MB | 1.0 s, 7 files, 0.34 MB | 0.7 | **0.7** | 9 / 9 | 0.68 | **0.01** |
| try | 0.9 s, 6 files, 0.15 MB | 0.8 s, 6 files, 0.15 MB | 0.3 | **0.3** | 7 / 7 | 0.00 | **0.00** |
| story | 1.0 s, 9 files, 0.30 MB | 0.8 s, 10 files, 0.20 MB | 0.5 | **0.5** | 8 / 8 | 0.67 | **0.04** |

A jump under 0.1 counts as good. On slow 3G the pages were stopped after 75 s, so front page, dart and launcher were not finished before the repair. The front page's 3D film (4 MB) still loads by itself on 4G: it is the page.
The dart page on a 390 x 844 phone still loads its model at once, because the model is already half on the first screen. On a 1280 x 800 window it now waits.

**Files in site/: 249 before, 218 after** (counted after the merge with dart-v1). The 46 paper pages are in 15 pictures.

## The five biggest files of each page, KB, nobody scrolling

| Page | Files |
|---|---|
| index | scene-01.js 332, scene-04.js 332, scene-02.js 332, scene-06.js 332, scene-07.js 332 |
| dart | head-dart_small.mp4 451, scene-01.js 332, scene-04.js 332, scene-02.js 332, scene-06.js 332 |
| launcher | head-launcher_small.mp4 497, head-launcher.webp 177, grain.webp 121, site.js 73, fonts.css 58 |
| films | cut15.mp4 1973, a_draw.jpg 143, cut15.jpg 123, grain.webp 121, site.js 73 |
| proof | head-proof_small.mp4 360, head-proof.webp 122, grain.webp 121, site.js 73, fonts.css 58 |
| why | grain.webp 121, site.js 73, photo-flight.webp 71, fonts.css 58, site.css 17 |
| build | head-build_small.mp4 602, grain.webp 121, site.js 73, fonts.css 58, head-build.webp 47 |
| next | head-next_small.mp4 397, grain.webp 121, site.js 73, head-next.webp 71, fonts.css 58 |
| try | grain.webp 121, site.js 73, fonts.css 58, site.css 17, edges.css 5 |
| story | grain.webp 121, site.js 73, fonts.css 58, story-lineup.webp 52, story-v32.webp 24 |

scene-NN.js are the pieces of the 3D model.

## Repaired

1. Front page, desktop: "The launcher" was printed over its own description. The page Next used the same style name.
2. Front page without 3D or with reduced motion, wide window: the words stood in a column one word wide.
3. Phone on a slow line: the whole menu stood open first, then the page jumped up.
4. The menu's words stood 12 px lower than the name, on all pages.
5. The 3D model of dart and launcher (4 MB) waits until it is on the screen. On a very slow line or with data saving it waits for a touch and says how far it is. The front page then tells the story in still pictures until somebody presses "Play the film". (Browsers without the Network Information API, such as Safari, load as before.)
6. Without JavaScript: films were black boxes. Now a picture that opens the film. Empty drawings now have a sentence, the hold in soils a list. Dead controls are gone, the menu is two rows.
7. The site script does not arrive: the menu still works.
8. Two faults for screen readers (a list with a paragraph in it, a row of photographs that the keyboard could not scroll). Soft grey on the sky made darker (4.4 to over 4.5).

## Checked and good

- axe-core, 10 pages, light and dark, 390 and 1280 px: no fault left. Focus is visible and never under the bar. Headings in order, one h1 a page.
- Contrast measured on the real pixels behind each text: one line left at 4.18, where it crosses a light speck of the ground's texture (page Why).
- 320, 390, 768, 1280, 1920 px: nothing wider than the window. Browser zoom of 200 % on a 1280 px window is the 640 px layout and was not looked at by itself.
- Without WebGL: pictures or a film in place of the model, on all three pages.
- Reduced motion: no film starts by itself, nothing slides.
- Films carry no speech, only made sounds. Each has a description for screen readers and words beside it, so no captions are needed.

## Not repaired

1. **Try it** does nothing without JavaScript, and no sentence says so. The team that owns the page has been told.
2. The table above was measured before the last merge. Try it, Next and Build were measured again after it: the same within 0.1 s and 0.1 MB.
3. Twice as large letters **without** page zoom: big figures and some bar labels run out of the window on the front page, Proof and Dart.
4. head-launcher.webp (177 KB) is the same picture for phones and desktops. A small one would cost one more file and save about 2 s on slow 3G (estimate).
5. The page Films starts a film of 2 MB at once. It is what one came for, but on slow 3G it takes a minute.
6. site/src, site/js and site/scene are only sources. Left out of an upload, about 80 files fewer. The GitHub workflow already leaves out src and scene.
7. No screen reader was run. The reading order was judged from the page's structure.
