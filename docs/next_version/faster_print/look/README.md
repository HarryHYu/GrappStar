# What it should look like

[WHAT_IT_SHOULD_LOOK_LIKE.pdf](WHAT_IT_SHOULD_LOOK_LIKE.pdf): the prints 01a to 10 after 20 minutes, after 1 hour, half way and at the end. It is also in the zip, folder `sheets`.

- `state.py` draws only the lines of plastic that the sliced file has laid down until that minute. The minute comes from the printer's own countdown inside the file (`M73`), so it is right to about 1 minute of the CALCULATED time. The real printer may be faster or slower.
- `make.py` slices the files again, draws and writes the page and `look.json`. When a print file changes: `print_these_next.py make`, `look/make.py`, `print_these_next.py page`. The test of the zip stops when the pictures are older than the files.
- `make.py check`: files 01a and 05 compared with the original shapes, cut off at the same height. The outlines agree to 98 percent or more ([check.json](check.json)).
- **Not compared with Bambu Studio's own preview.** Its picture export does not run on a computer without a graphics card, and its window first asks for a yes to the maker's terms, which only the owner of the printer can give. To check by eye: slice 01a, open the preview, pull the slider to the layer number under the picture.
- "Normal" and "not normal" come from the shapes and settings in the files and from common experience with PLA and TPU. Nothing has been printed yet.
