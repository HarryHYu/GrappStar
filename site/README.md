# The website

- **What lies here:** the pages of the website. **State:** still being made, and not online. Every picture in it is made by a computer, and the pages say so.
- **What is old:** nothing here. Older pages lie in `base/site` and `kedge/site`.
- **Where to begin:** open `index.html` with a double click, in a copy on your own computer. GitHub shows only its text.

To put it online: [PUT_IT_ONLINE.md](PUT_IT_ONLINE.md). To change a page: change it in `src/pages`, never here, then run `python3 site/src/build.py`.

## The front pages (since 29 December)

`index.html`, `machine.html`, `where.html` and `help.html` are what a stranger meets first. They have their own light frame: `css/front.css` and the function `front` in `src/build.py`; a page takes it with the line `@front 1`. The older detail pages keep their frame. The 3D film that was the home page is now `mission.html`.
**Logo:** replace the one file `logo.svg`. **Short films:** `media/story/*.mp4` with a still of the same name, cut out of the project film's clips in `docs/media/film`.
**Contact:** `help.html` has no address yet, on purpose.
