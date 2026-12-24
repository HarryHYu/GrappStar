# The line on the printed drum under a real pull

24 December 2026. **CALCULATED by hand** (`drum_line.py`, `out_drum.txt`), sizes from the drawing, line and rubbing GUESSED or from others as marked. Nothing was printed, wound or pulled. Drum: core 40 mm across with a 26.5 mm hole, groove 10 mm wide, rims 63 mm across, the flat rim 2.5 mm thick, plain PLA.

**Answer.** The drum holds: the core with a wide margin, the rims as long as not all 9 m are pulled in hard. **What really goes wrong is the line itself: a tight turn bites between loose ones.** Then it does not run off freely, and at a shot it would stop the dart. It costs nothing to prevent: wind side by side and tight, and after a hard pull take it all off by hand and wind it new.

## Does the drum hold?

| Line 1 mm | Presses on the core | Squeezes the core's ring | Bends the flat rim at its root |
|---|---|---|---|
| Winch evening, 5 m, all lifted at 28 N | 5.0 MPa | 18 MPa | 4 to 13 MPa |
| Launcher, 9 m wound with 5 N, the last 2.2 m pulled in with 40 N | 3.4 | 12 | 13 to 45 |
| All 9 m pulled in with 40 N (nobody plans that) | 12.2 | **43** | **26 to 87** |
| Breaks at, PLA (small solid test bars) [1] | | tension 39 | bending 76 |
| Breaks at, PPA-CF [2] | | tension 168 | bending 208 |

**Formulas.** One layer presses with p = T / (R x d): 40 N / (20 mm x 1 mm) = 2.0 N/mm² = 2.0 MPa. Layers add up, p = sum of T / (R x d). That is too high on purpose, inner layers go slack under outer ones. Ring under pressure from outside (Lamé): 2 p Ro² / (Ro² - Ri²) = 3.56 p, with Ro 20 and Ri 13.25 mm. Rim: a plate held at the core, loaded by 0.3 to 1.0 times the pressure in the pack; how much a pack of cord pushes sideways is GUESSED, so the range is wide.

- **Core:** gets narrower by 0.09 mm in the evening, about double after hours (GUESSED). There are 0.25 mm of room to the shaft. So: **never leave the line tight over night,** the drum could grip its shaft.
- **Rims:** the weak place. Black plastic would hold more than twice as much, but it is not needed. The drum stays plain.
- **Thicker line:** 1.25 mm: 8.2 m fit with 2 mm of rim to spare. 1.5 mm: only 5.7 m, 9 m would stand over the rim. The evening's 5 m fit in all cases.

## Does an outer turn bite in?

**Yes, as soon as there is a gap.** A tight turn lies in the valley between two turns under it and pushes them apart with T/R x tan(30°)/2 = 0.52 N for each mm at 40 N. Rubbing holds them with only 0.11 to 0.34. So winding tighter alone does not stop it. **Turns that stand rim to rim do:** then the rims carry the push. Rope makers say the same: a loose first layer opens and the next one wedges in [3], a loaded rope dives into the layer below [4].

## How many turns must stay on?

Euler: pull left at the knot = pull x e^(-2 pi mu n). Dyneema on aluminium: mu 0.085 [5], on PLA nobody told us, so 0.05 to 0.15.

| Turns left | 1 | 3 | 5 | **8** |
|---|---|---|---|---|
| Of 40 N the knot feels | 16 to 29 N | 2 to 16 | 0.4 to 8 | **0 to 3** |

**Eight turns, that is 1 m of line.** The rope maker says eight for the same kind of line [4]. With less it does not fly off, the knot holds it, but the line saws at the sharp edge of its hole. Of 9 m then 8 are free, the dart flies about 5 to 6 at most. (The winch on the cart has its mark at 40 cm, three turns: enough for its 5 kg by the same table, 1 m is better and does for both.)

## What he sees, and what helps

| He sees | It is |
|---|---|
| The line comes off in jerks, or sits under its neighbours | it bit in |
| A white line at the foot of the rim, or the rims stand further apart | the rim gives way: stop, photo |
| Collar free, drum still turns hard | the core grips the shaft: line off, wait an hour, try again |

**In one line, for nothing:** wind side by side from rim to rim, held back with half a kilo, 1 m always stays on, and after every hard pull all line off by hand down to the mark and on again.

**For the launcher too:** the motor sheet's test before a shot, 10 cm of line off by hand, does not find a bite that sits deeper. After a pull with the winch all of the pulled line has to come off once.

## Sources, all opened

[1] [Data sheet PLA Basic](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf), other PLA differs. [2] [Data sheet PPA-CF](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/916/product_id/2729), across the layers only 57 and 63. [3] [Winding on smooth drums](https://unirope.com/?p=1996). [4] [Winding rope on a winch](https://samsonrope.com/resources/arborist/winding-rope-on-a-winch). [5] [Friction of lines](https://www.practical-sailor.com/?p=818467). They write about ropes many times thicker than ours.

## Not checked

Is his line really Dyneema, and how thick. How it packs when a hand guides it. Creep of PLA in the sun. The other rim, a cone 2 mm thick, was not calculated: it is stiffer by its shape (judgement).
