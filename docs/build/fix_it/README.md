# What is wrong? The help page for the first tests

Open **`fix_it.html`** in the browser of the phone. One file, works without internet, remembers the place.

| File | What |
|---|---|
| `fix_it.html` | the page. Made by `build.py`, do not edit |
| `tree_a.py`, `tree_b.py`, `tree_c.py` (small tests) | the questions and answers, each with its source |
| `page.html` | look and buttons |
| `build.py` | `python3 build.py` makes page and `SOURCES.md`; `--pics` draws the pictures again (needs Pillow, pdftotext, pdfimages, node with Playwright, and the branch `helper/brief` fetched) |
| `test_tree.js` | `node test_tree.js` walks every way: no dead ends, no circles, pictures there, a red page before every danger |
| `test_page.js` | `node test_page.js 360` presses every button in a phone sized browser |
| `SOURCES.md` | file and line for every answer, and which words are our own |
| `NO_ANSWER.md` | faults without an answer in our papers |
| `shots/` | sixteen photos of the page |
