# Page check of the website (site/*.html)

10 pages, each at 390 and 1280 px width, every screen height as a screenshot (Chromium, local server). Buttons clicked with the mouse.
Nothing was repaired. Screen numbers below are in scroll order.

One line per fault: page | width | what is wrong | how sure | say or do it better. Worst first.

## Faults

- index | 390 and 1280 | "Sound: off" does nothing on the first screen: the opening heading block lies over the button and takes the click. It works after scrolling. | sure (clicked twice, both widths) | Put the button above the caption layer (z-index) or let the caption pass clicks through.
- index | 1280 | "Go deeper": the title "The launcher" is wider than its column and runs over its own text ("turns ... watch the gap come round"). | sure | Smaller title, or title above the text.
- films (against launcher, index) | both | "Pull": "then as fast as calculated, about 11 cm a second". Launcher table: winding 5 to 7 cm a second; index: five metres in a minute and a half (about 5.5 cm a second). | sure they differ | "about 6 cm a second", or say that the film runs about twice as fast.
- why against next | both | "22 cases with a source", 8 of them in loose sand or soil; next: "25 public reports", only 3 in loose soil. A reader cannot tell these are two lists. | fairly sure | One list, or name what differs between them.
- index, proof | both | Counting numbers overshoot before they settle: 22,081 and 21,999 seen for 22,000; 37,598 for 37,036; 7,600 and 112 animate the same way. For about a second a wrong number stands there. | sure | Count up without overshoot.
- index | both | Screen "The winch pulls, the dart should hold": while the film moves, the whole caption is half transparent and hard to read over the bright winch. | fairly sure (seen at one scroll position) | Keep the caption solid until the next one comes.
- next (against every footer) | both | "We changed it on 24 December" while every page says "State of 23 December 2026". | sure | Update the state date.
- proof | 1280 | "What did not work": the third card is cut through its words ("Still no way to stand up aft"). The Next button moves it. | sure it is cut; meant as a slider | Show whole cards, or fade the edge.
- index (against proof) | both | The winch film shows "17 N pull in the rope, calculated"; proof says 17 N (dry sand) was a number taken back. Different things, same figure. | not sure it misleads | Show another moment, or "pull at this moment".
- dart | 390 | The row of part names is cut at the right ("Body", then a sliver), with no sign that it slides. launcher does the same ("Big gear wit"). | fairly sure | Fade the right edge.
- next | 390 | The chart "A small rover in dry, loose sand" is a picture whose words are too small to read on a phone, and no tap to enlarge was seen. | sure it is small; enlarge not tested | A phone version, or tap to enlarge.

## Checked and fine

All 28 films (at each width) loaded without error (loading was checked, not the whole playback); no broken picture, no console error, no sideways scrolling at either width.
Play the film, Skip to the numbers, Menu, Throw, All 20 parts, All 33 parts, Another landing, the tip direction switch, Forward,
the two "+" lists, the proof slider and the paper sheets (also by #sheet- link) work. No screen-high empty gap. No spelling mistake found.
Not checked: sound itself, dragging the 3D models, real phones, Safari.
