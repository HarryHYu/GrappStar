# Story of the design: what is there and what was checked (23 December 2026)

There:
- `docs/report/HOW_IT_GOT_HERE.md`: 16 steps with date, problem, change, kind of evidence and proof.
- `docs/media/story_lineup.jpg` (3840 x 640): dart versions 29 to 37, folded, one camera, one scale. Script `docs/media/src/story.py`.
- `site/story.html` with `css/story.css`, `js/story-page.js`, one picture per version. Other pages unchanged.
- `site/src/build.py`: one line, so that a page outside the reading round builds (its foot leads to Proof). `app/site.js` rebuilt.

Checked:
- All ten pictures looked at. `site/src/check.py`: 0 faults.
- Chromium at 1440 and 390 px: no sideways scroll, the dart changes with the text. Reduced motion and no script: each step has its own picture.

Uncertain:
- Versions 29 to 31 arrived in git on 3 November; earlier dates come from the notes. Versions before 29 have no meshes and are left out.
- Each picture is the last saved state of a version. Version 36 already has the sharp tips, so it is not exactly what was printed.
- Colours follow one rule for all versions. They are not the colours of prints.
- The numbers (torques, margins, strengths) are quoted from the project's notes, not recalculated.
- Steps 3 and 12 were choices as much as findings, and are marked so.
- The page is not linked from the menu or any other page yet.
