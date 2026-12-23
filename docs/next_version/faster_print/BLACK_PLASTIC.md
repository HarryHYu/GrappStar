# Before the first black print (PPA-CF)

**Print one small piece first: `black/FIRST_BLACK_PIECE_PPACF_with_brim.3mf`, 44 minutes, 10 g. Do not print the strong black dart parts yet: your five measurements must be in and round 11 of the dart must be out.** Hours are calculated by Bambu Studio 02.09.02.65. Nothing black has been printed.

## 1. What our files say, and what the maker says

| Setting | Launcher files 5 and 6 | Maker, for its own PPA-CF | Verdict |
|---|---|---|---|
| Filament name | "Generic PPA-CF" | has its own profile | a guess: nobody told us your roll |
| Nozzle, bed, chamber heat | 290, 100, 60 °C | "280 - 310", "100 - 120", "50 - 80 °C" [1] | right |
| Speed | 80 to 100 mm/s, only thin gaps faster | "< 100 mm/s" [1] | right |
| Plate | Textured PEI | smooth or textured PEI [1] | right |
| **Glue** | **not mentioned anywhere** | "apply a thin coat of glue stick" [2]. Not the liquid glue | **missing** |
| Brim | file 5: 8 mm. File 6: none | recommends one against lifting corners [3] | file 6 is a risk, look at its first layers |
| Inside | 100 % full | "avoid a fill rate above 50%" [3], against warping | our choice for strength. So glue, brim and a closed door matter more |
| Supports | none | | right, these parts need none |
| **Drying (our sheets)** | **70 or 80 °C, 8 hours** | **oven 100 to 140 °C, 8 to 12 h, or heatbed 110 to 120 °C, 10 to 12 h** [4] | **wrong, too cold** |

**The dart's black files hold no settings at all**, only shapes. The same goes for the launcher's black fit test (1b). Opened as they are, they print with whatever was set last. Round 11 should come as a ready file: tree supports from the build plate only, "Don't support bridges" on, 8 mm brim on frame and leg. That rule is fine: the longest bridge in the round 10 parts is 13 mm, the maker gives about 40 mm.

## 2. Get ready

1. **Nozzle.** It must be hardened steel, 0.4 mm. Read the mark on the hotend or the printer's screen; I could not find out what yours has. Use the main nozzle and an outside spool. "All AMS Series NOT Compatible" [2]. No sharp bends in the tube, this filament snaps.
2. **Dry the roll on the printer's own heatbed:** 110 to 120 °C, 12 hours, under its cardboard box, turned over after 6 hours **with gloves, it is hot**. First check that the spool can take the heat. The maker's cardboard spool can (145 °C). For another brand do what its label says. **Never the kitchen oven or microwave**, the maker rules both out [1]. An AMS dryer may not get it fully dry [4]. Then print at once, or keep the roll in a closed box with drying bags.
3. **Still wet?** Popping sounds at the nozzle, bubbles, many strings, a rough surface, holes [4]. Stop and dry again.
4. **Plate.** Wash it with dish soap and hot water, let it dry, thin coat of glue stick. Door and lid closed. Air the room, and do not sit beside the printer.
5. **Watch the first layers.** Bad signs: a line that does not stick or gets dragged along, gaps between lines, a corner or the brim that lifts. Stop at once, wash, glue again.

**Taking supports off:** within 2 hours, before they take up water [5]. Cut-resistant gloves and safety glasses: the maker warns of tiny splinters that you cannot see [2]. Small pliers, pull away from you. Do not sand dry. If you must smooth a spot: wet, outside, with a dust mask, and wipe up the mud. (Wet and mask are my careful advice; the maker asks for gloves, goggles and fresh air.) Splinter or dust on the skin: rinse, do not rub.

## 3. The first piece: the short plug with a rib

It is one piece of the launcher's own fit test, with the same settings as the big black plates. The small round 11 plate is plain and soft plastic, so it does not test this. Heating up may come on top of the 44 minutes.

| Look at | Good | If not |
|---|---|---|
| Sound and surface | no popping, few strings, even dull black | dry again |
| Bottom | flat, brim held all round | wash, glue, door closed |
| Weight without brim | about 10 g | much lighter: plastic did not flow, stop |
| Try to snap or peel it by hand, gloves on | nothing opens between the layers | dry again; if it stays, send a photo |
| Push it into the steel one-way bearing, rib in the slot | in by hand, grips one way, turns the other | do not file. Send a photo, one number is changed |

All good: next the launcher's black plate, but only when its plain parts have passed their tests. From the fit test 1b do **not** print the piece with the teeth: the program says it has a floating spot.

## 4. Is time or money lost?

A little time, no plastic. "Generic PPA-CF" allows 6.5 mm³ a second, the maker's own profile 8. Both stay under 100 mm/s.

| Plate | Generic PPA-CF | Bambu PPA-CF | Grams, both |
|---|---|---|---|
| Launcher, file 5 | 21.7 h | 19.0 h | 458 |
| Motor parts, file 6 | 5.3 h | 4.6 h | 118 |
| Dart, round 10 (only to compare) | 5.5 h | 5.2 h | about 81 |

So if the label says **Bambu PPA-CF**, choose that name for the filament: 3.5 hours less for files 5 and 6 together. Otherwise leave it. The money goes in a failed plate: file 5 is 458 g on one plate. That is why the 10 g piece comes first.

## To correct in other files (I changed none)

- "70 C for 8 hours" in `base/tools/stages.py` (sheets 1 and 2) and "80 C for 8 hours" in `docs/build/src/04_printing.md`; both come back in the build guide. The problem finder `docs/build/fix_it/tree_a.py` has it too.
- Glue stick, drying and gloves are missing on HOW_TO_OPEN_AND_PRINT.

**Not checked:** a real print, your roll's brand, your nozzle, the buttons for drying on the X2D's screen. The maker's numbers are for its own roll.

Sources, all opened: [1] [data sheet PPA-CF](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/916/product_id/2729) (a shop's copy), [2] [maker's shop page](https://us.store.bambulab.com/products/ppa-cf), [3] [maker's carbon filament guide](https://wiki.bambulab.com/en/filament/petcf_ppacf), [4] [maker's drying guide](https://wiki.bambulab.com/en/filament-acc/filament/dry-filament), [5] [maker's guide after printing](https://wiki.bambulab.com/en/filament-acc/acc/print-finish-adv).
