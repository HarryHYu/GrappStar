# Is my number normal?

After two garden mornings there are about 36 pulls. This folder shows them beside pulls that other people measured.

**Nothing of ours is measured yet.** Blue boxes and open circles are our calculated guesses. The grey marks are measured by others.

| File | What |
|---|---|
| **IS_IT_NORMAL.pdf** | one page for the evening after the garden |
| where_numbers_land.png | the whole picture: pulled level and straight up, dry grains and soil that sticks |
| **BLOCK_PULL.pdf** | one page: a small test in the garden for how sticky the soil is |
| TWO_OUTLIERS.md | why our damp sand is so weak and our lawn so strong |
| pulls_of_others.csv | every pull we read, with page or table, link, repeats, and why it is not in the picture |
| picture.py, make_page.py | draw both again with your own middle pulls |
| outliers.py, make_block.py | the sums and the page of the block pull |
| collect.py | how the table was put together. Its three hand read tables are not kept here |

**After a test:** `python3 scripts/after_a_test.py FILE`. It draws the picture into `docs/report/measured/normal.png`: before round 12 all pulls together, the pieces not told apart (whoever looks early is fooled by luck), after it with the middle pull of each piece. The page to print with your pulls: `python3 docs/report/is_it_normal/make_page.py`, only after round 12. Invented numbers get a red stamp and never replace the real files.

![Where would our numbers land?](where_numbers_land.png)

## The common scale

force / (weight of a cubic metre of soil x depth x depth x width), against depth / width. For loose dry grains this is a fair scale. **In soil that sticks it is rough:** there small things look stronger than big ones, because sticking does not grow with depth. The soil weights for our own pieces are guessed (12.5 to 17 kN per cubic metre).

## What we found: 126 pulls from 12 sources, 96 from 9 sources in the picture

| Source | Thing | Read where | Pulls in table / picture |
|---|---|---|---|
| [Christensen 1961](https://www.geo.dk/media/1390/geodgibulletinno12.pdf) | wooden sticks 5 cm, dry sand, level | Table I, page 14 | 12 / 12 |
| [Jugdernamjil 2021](https://cot.unhas.ac.id/journals/index.php/ialt_lti/article/download/1074/855) | steel pipe and bar 1.6 cm, dry sand, level | Fig. 7, page 21 | 12 / 12 |
| [Albert 1999](https://www.barabasi.com/media/pub_imports/files/59.pdf) | thin rods held stiff, glass beads, level. Weight of the beads guessed by us | Fig. 3 and 4 | 12 / 12 |
| [Swick 1984](https://vtechworks.lib.vt.edu/bitstreams/c97db5f0-82c4-4791-9446-20cc8b586f31/download) | steel blades held stiff, artificial soil of sand and clay, level | Table 1, pages 60 and 61 | 9 / 9 |
| [Spike anchor 2022](https://arxiv.org/pdf/2205.00840) | leaning spike with a second one as helper, dry and damp beach sand, level | Fig. 5, page 7, and text page 6 | 11 / 11 |
| [Students for NASA 1995](https://ntrs.nasa.gov/api/citations/19950006277/downloads/19950006277.pdf) | augers 4 to 10 cm, moist crushed granite | Fig. 21 and 22, tables pages 57 to 64 | 23 / 11 |
| [Houette 2023](https://par.nsf.gov/servlets/purl/10493573) | printed root models, dry sand, up | Table 1, page 9 | 12 / 12 |
| [Root type anchor 2025](https://arxiv.org/pdf/2511.10901) | growing tubes, dry grains, up. Weight of the sand guessed by us | Fig. 2B, 4A, 5, 7E, 8C | 17 / 16 |
| [Li 2025](https://gravishlab.ucsd.edu/PDF/RoboSoft_2025.pdf) | soft digging robot, dry grains, up | text page 5, Fig. 8 | 4 / 1 |
| [Smiley 2003](https://auf.isa-arbor.com/content/isa/29/5/295.full.pdf) | stakes for trees, pulled at a slant | text page 296 | 6 / 0 |
| [Kainth 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf) | small plough, dry sand; depth not given | Fig. 9, page 6 | 4 / 0 |
| [Bird 2025](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n) | small ship anchor, dry sand; force scale not certain | Fig. 5 and 6 | 4 / 0 |

One line can be the mean of several pulls. Numbers from a figure are read by eye against the axis. Long tables were not copied whole: at most 12 lines each, spread over all widths and depths.

**Not counted:**

- Tent pegs of a hiking magazine (32 to 243 N): the page refused us this time. Another sheet of ours read them earlier.
- A paper on small plates (page gone) and two archives that did not answer.
- An open data set on screw piles: all its tests ran at 15 times normal weight.
- Two sets of numbers that a paper only repeats from others, or whose sand was pressed down with 100 kPa.
- Insects and razor clam robots: we found no measured pull out force.

## Which of our guesses lie outside everything measured?

| Guess (best guess on the common scale) | Others measured | So |
|---|---|---|
| dry sand, level: 1.1 to 2.3 | 0.8 to 7.5 without the spike | inside |
| settled soil, level: 23 to 35 | 12 to 46 | inside, but only two sources, and neither is garden soil |
| dug bed, level: 10 to 14 | 12 to 46 | three of the four sizes lie a little below. Nobody measured a dug bed |
| **firm lawn, level: 56 to 87** | 12 to 46 in soil that sticks | **above everything measured in such soil.** Thick stick 15 kg, middle stick 13, wide screw 11, thin stick 8 |
| **damp sand, level: 7 to 11** | 60 to 146, one source | **far below.** But that was firm beach sand, a leaning spike and a helper, and it still held when they stopped |
| bucket, straight up: 5.5 to 7.4 | 6.6 to 36 in stamped, moist granite | the two sticks lie a little below, the long screw inside |
| plate, ploughs, dart | nothing on this scale | cannot be judged |

**Why? One assumption decides both: how sticky the soil is.** [TWO_OUTLIERS.md](TWO_OUTLIERS.md) changes one thing at a time. The spike stands just as high in dry sand, so it says little about damp sand. Seven measured fields were as sticky as our lawn, so the lawn guess is not shown to be wrong. No source measured a lawn with roots.

**We found no mistake in our own sums.** So no guess was changed and no new line was added. After the first pull nobody changes one.

## One paragraph for the report

> We compared our calculated guesses with 96 measured pulls of small sticks, blades, augers, root models and robots from nine published sources, on one common scale: force divided by the weight of the soil, the depth squared and the width. In dry sand our best guesses lie inside what others measured. In settled soil they do too, but only two sources could be compared, and neither used garden soil. Our guess for a firm lawn lies above everything measured in soil that sticks, and our guess for damp sand far below the only source, which pulled a different kind of anchor. Nothing of our own has been measured yet.

Check: `python -m pytest -q docs/report/is_it_normal`
