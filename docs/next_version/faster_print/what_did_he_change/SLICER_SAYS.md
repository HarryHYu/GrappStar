# What Bambu Studio asks and what it says

Made by `page.py`, change nothing here by hand. 24 December 2026, Bambu Studio 02.09.02.65, X2D with 0.4 mm nozzle, files 01a, 02 and 03 of the first week.

**How we know it.** Time and grams: the real program sliced every variant (CALCULATED by it, nothing printed). The questions: the words are the program's own, read out of the program. **We did not see its window:** at the first start it wants its owner to accept terms, and that is not ours to do. So which question comes, and in which order, is judged from these words and from what stands in our files (GUESSED). Without a real printer nobody here can see the last window, the filament box, the messages on the printer's own screen, or the order on a Mac.

## What did he change? Read it from time and grams

| He did | 01a | 02 | 03 | Then |
|---|---|---|---|---|
| nothing, the file as it is | 2 h 52, 110 g | 46 min, 21 g | 56 min, 23 g | print |
| roll: Bambu PLA Basic | 2 h 13, 112 g | 41 min, 21 g | 52 min, 23 g | print, if the label says so |
| roll: Bambu PLA Matte | 2 h 12, 120 g | 41 min, 23 g | 52 min, 25 g | print, if the label says so. Our strength sums do not know Matte |
| supports switched on | 2 h 52, 110 g | 48 min, 21 g | 56 min, 23 g | supports off again, then print |
| PLA Basic and supports | 2 h 13, 112 g | 42 min, 22 g | 52 min, 23 g | supports off again, then print |
| "0.24mm Standard" chosen, our settings kept | 2 h 52, 110 g | 46 min, 21 g | 52 min, 22 g | open the file again |
| "0.24mm Standard" chosen, our settings thrown away | 1 h 26, 39 g | 32 min, 11 g | 50 min, 22 g | **do not print: nearly hollow, 15 % inside.** Close without saving, open as project |
| the same, and PLA Basic | 1 h 13, 40 g | 30 min, 11 g | 44 min, 23 g | **do not print: nearly hollow, 15 % inside.** Close without saving, open as project |
| opened with "Import geometry only" | 1 h 38, 39 g | 35 min, 11 g | 53 min, 23 g | **do not print: nearly hollow, 15 % inside.** Close without saving, open as project |
| the same, and PLA Basic | 1 h 21, 39 g | 32 min, 11 g | 49 min, 23 g | **do not print: nearly hollow, 15 % inside.** Close without saving, open as project |
| the same, and PLA Matte | 1 h 21, 42 g | 32 min, 12 g | 49 min, 25 g | **do not print: nearly hollow, 15 % inside.** Close without saving, open as project |

- **01a says about 40 g, or 02 about 11 g: the settings of the file are gone.** That is the one that matters: the pieces would be nearly hollow and much weaker, and our stop kilos would not be true for them.
- **Less time, the same grams or a little more:** another roll was chosen. Matte weighs more than Basic: that tells them apart.
- **Supports can not be read from the numbers of 01a and 03:** they need none, so the program adds none. With 02 it is 2 minutes more.
- **The white card weighs the same with every change:** it is so thin that it has no inside. Its numbers tell only the roll. Nothing is lost: it only has to be flat.
- **Not in the table: the speed chosen on the printer's own screen.** It changes the real time, not what the program says. The wrong nozzle can not be read from the numbers either, as far as we could try.
- **No line fits?** Do not guess. Ask for a photo of the whole window, left side too. `python page.py 01a 2:05 96` says which lines fit.

The X2D has no preset called draft. The coarsest one is "0.24mm Standard". Our files 01a and 02 are coarser already (0.28 mm).

## What it asks, in the order we expect

**On opening**

| What it is about | Its own words | Press | Does it come? |
|---|---|---|---|
| The program is older than the file | "Importing a newer 3mf file may cause compatibility issues." | Better: update Bambu Studio first. Our files are from version 02.09.02.65 | only with an older program |
| Another project is still open | "The current project has unsaved changes, save it before continue?" | Do not save, if nothing in it is yours | only if something was open and changed |
| Settings were changed before | "You can keep the modified presets to the new project or discard them" | Discard | only if somebody changed settings before |
| What to do with the file | "Open as project" | **Open as project,** OK. Never "Import geometry only" | yes, when the file is dragged in. Not if somebody once ticked "remember" |
| Another printer is connected | "The printer model and settings in this 3MF file don't match the connected printer." | It should not come: file and printer are both X2D. It comes: No, and a photo into the chat | no |
| Nozzle and filament box are not read yet | "The nozzle type and AMS quantity information has not been synced from the connected printer." | No. The file knows the nozzle: two times 0.4 mm, standard. (Another nozzle is in the printer? Then say so in the chat) | perhaps, once the printer is connected |

**On the left, before slicing**

| What it is about | Its own words | Press | Does it come? |
|---|---|---|---|
| Nothing asks here | "Sync filaments with AMS" | Do not press it. Look only: printer X2D 0.4 nozzle, plate "Textured PEI Plate", one filament. Only the roll may be changed, to what the label says | it is a button |
| Another preset was touched | "contains the following unsaved changes:" | You came off the way: close without saving, open the file again | only if the preset is changed |

**After "Slice plate"**

| What it is about | Its own words | Press | Does it come? |
|---|---|---|---|
| A warning below the picture | "There are warnings after slicing models:" | Our three files give none. One comes: something was changed. Photo | no: sliced here, no warning |

**After "Print plate", the last window**

| What it is about | Its own words | Press | Does it come? |
|---|---|---|---|
| Which printer | "Send print job" | Choose your X2D | yes |
| Which roll | "Not all filaments used in slicing are mapped to the printer." | Click the coloured box and choose the place where the PLA really is, the box (AMS) or the holder outside. It must feed the left nozzle, the main one | perhaps |
| The roll is written down as another plastic | "The filament type setting of external spool is different from the filament in the slicing file." | Is PLA really on it? Then set PLA for this place on the page "Device". Something else is on it: change the roll | perhaps |
| The roll may be too small | "may be insufficient for this print. Please refill or replace it." | Weigh the roll, see the first page of the zip | perhaps, only with the maker's own rolls in the box |
| Film of the print | "Storage needs to be inserted to record timelapse." | Switch Timelapse off | perhaps, only if it is on |
| Bed, flow and nozzle check | "Auto Bed Leveling" | Leave the switches as they are | they are switches, no question |
| The nozzle is another one | "The nozzle type doesn't match. Please re-slice." | Stop. Photo into the chat | should not come |

**Anything else, or two of them at once: press nothing, photo into the chat.**
