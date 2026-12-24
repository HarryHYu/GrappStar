# What the website is made of, but no visitor needs

`scene/` is the 3D film of the website: its program, its data and the tools that made the data. `python3 site/src/build.py` packs it into `site/app/`.
It lies here and not in `site/`, so that the folder that goes online stays small. After a change in `scene/`, run `build.py`, then `site/src/check.py`.
Do the drills turn the right way? `node site_sources/scene/tools/check_drills.mjs`
