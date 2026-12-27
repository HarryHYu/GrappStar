# The project film, third version: the build on the beat

The student has seen the build with his song and said what he wants. This page is only about what is new; [SHOTLIST.md](SHOTLIST.md) (rules for every helper) and [SHOTLIST2.md](SHOTLIST2.md) still count. The song itself belongs to somebody else and is **not** in this repository. Do not look for it, do not put it here.

## The clock of the build

**0 is the drop of the song.** One beat is 60 / 83.95 = 0.7147 s, a bar has 4 beats. `beat.at(n)` in beat.py is the second of beat n. Lengths: `python3 timeline.py`.

| shot | clock | who |
|---|---|---|
| mo4c_orbit (5 s) | before | MOON |
| mo4_empty | stays | |
| **bu0c_rise** (4.5 s) | -4.5 to 0 | BUILD |
| **bu1c_dart** (17 s) | 0 to 17.0, beats 0 to 23 | lead |
| **bu2c_launcher** (17.25 s) | 17.0 to 34.25, beats 24 to 47 | lead |
| **bu3c_drop** (53 pictures) | 34.25 to 36.46, beats 48 to 50, then it falls; the song itself holds its breath there for a third of a second | lead |
| **bu4_title** (274 pictures) | 36.46 to 47.87: beat 51 is its first picture, the song comes back with full force; the voice says the name when all words stand, GRAPP on beat 61 and STAR on beat 63, two beats each; ends on beat 67. From picture 206 on the last picture stands, punch.py moves in | END |

What he said, in short: no jump of the camera at the start; nothing scattered, nothing floating about; the body comes **from far away while the song winds up** and is **slammed into place on the drop, with one big shake**; then the parts click in on the beat, small ones on 1, 2, 3, a big one on 4, with only a **very small** shake and a **very small, nice** flash; fast, no waiting; nobody talks; every label says **exactly which part it is** (BNO085, DRV8833 ..); no silence when the launcher falls; the title **real tough**, held longer with the beat going, then the letters flow down and open into the full name.

## bu0c_rise (film_rise.py, new; 108 pictures), helper BUILD

The song winds up for 4.4 s. One smooth, unbroken eye flight from the last picture of mo4_empty (`worlds.HAND`, the lonely rover, at rest) to `film_build.camera_at(DROP)` (close on the hanging frame, 222 mm wide). No whip, no jump; it starts slowly and gets faster.

- The body of the dart (the part "frame" of plan_dart, empty, black) begins as **a tiny dot far away in the black sky** above the hills. On the song's first three hits (0.40, 0.99 and 1.71 s after the song begins, the song begins 4.405 s before the drop) sunlight flashes on it once, like a star. It turns slowly, comes nearer, bigger and bigger, faster and faster (it looks best when its size in the picture grows by the same factor in every second), comes round in a bow in front of the eye and is **slammed to a dead stop exactly on the drop** at its place. In the last 0.4 s it nearly fills the picture; real motion blur.
- No other part is there. The Cloud and Ring things of the old film_rise.py go.
- Light as in aura() now: the ground goes dark while the song rises, only an edge light on the body, brighter towards the end; on the drop the normal light is back (`aura` for t >= DROP must meet the light of film_build.take without a step). The body has to be **readable** against sky and ground all the time.
- Everything has to join bu1c without a jump: same pose, same light, same camera in the last picture of yours and the first one of bu1c. The big shake is added later on the finished pictures (punch.py), leave it out.
- `film_build.DROP` holds the clock of the drop. In the code of today it is 1.5, the lead changes it to 0 in the next hours: use the name, not the number.

## bu4_title (film_title.py, over_title.py, new; 274 pictures, 206 of them drawn), helper END

**The biggest moment of the film.** He wants it "more expressed, real tough". Beats of the song in this shot: k * 0.7147 s for k = 0 to 12.

- **Beat 0, cut:** the eye is low, near the ground in front of the big rover, and looks up. In the first picture the launcher hits the deck (it fell in the shot before; it bounces as film_base does it) and **huge letters GRAPPSTAR slam into the ground behind the rover**, three to four times as high as the rover, so heavy that the ground jumps: a wall of dust shoots out from their feet, stones hop, the rover rocks. Real 3D letters: thick, blocky, dark steel or titanium with worn bright edges, lit hard from behind and from the side by the low sun, black sky with stars, long shadows. All nine letters readable from the first second on, also on a phone. It must look like the title of an action film, not like a school slide.
- **Beats 0 to 4:** it stands. The eye creeps in slowly. On every beat the edge light pulses a little and a bit of dust jumps at the feet; no other effects, no lens flares, no glitch.
- **Beat 4:** the letters come down one after the other (each takes about half a beat, they start a quarter to half a beat apart), fly forward with weight, and land under each other in a column at the left of the picture, still steel. As each one lands, **its word opens out of it to the right**: **G**round, **R**etaining, **A**nchor, **P**rojectile, **P**laced, **S**elf, **T**ensioning, **A**uger, **R**ig. The rest of the word may be flat white writing (over_title.py) or steel too, whatever reads best. By beat 8 all nine are there, rover with launcher big at the right.
- **Beats 8 to 12:** it stands, to be read. Last picture: still, it cuts to the garden on beat 12.
- Every word at least 1/16 of the picture high. Keep the bottom left corner free (below 93 % of the height, left half): the small line "Computer animation" stands there.
- Only free fonts (OFL or Liberation); licence next to the file. Nothing else is written, no slogan.
- The rover with solar cells, launcher and dart on it: as `film_base.lifted` builds them after the fall (`FALL`, `HIT`). Use names, not numbers: the lead moves the clock in the next hours. As long as film_base still has its old times you can start your shot at its old HIT.
- The big shake at beat 0 is added later on the finished pictures (punch.py): leave it out of the camera, but do move things (ground, stones, rover).

## Webcam and video receiver (film_gear.py, new), helper BASE

The prototype has a **Logitech MX Brio** and an **RC832** (5.8 GHz video receiver). Now there is a black cube on a stick and an invented box. Look at good photos of the real ones (maker's page, shops, reviews) and model them as exactly as our other parts, no maker's logo needed:

- `webcam(root)`: 98 x 44 x 36 mm without the clip, graphite, aluminium front, the big ring round the lens, glass with a real lens inside. On the same post, with its lens at the same place and looking the same way as `film_launch.Watch` does it now, so that the pictures it "sees" stay right.
- `receiver(m)`: takes the place of `film_base.receiver`: 80 x 65 x 15 mm, metal case, its display, buttons, aerials, sockets as on the real one (count them on photos). Give the place of the yellow video plug (`AV`) and the way of the yellow cable to the computer again; `check_wires.py` must stay clean.
- A still of each, close, 1280 x 720, to `docs/media/film/parts/toons/still_*.jpg`.

## mo4c_orbit (5 s, 120 pictures), helper MOON

mo4b_orbit, but **"just go zoom out and trace the path faster and done"**: no words at all (no 1.68 km/s, no 1 hour 48), no voice. The whip to the anchor, the race after it and the climb take 2 s at most, then the whole Moon is there and the thin orange line goes **all the way round** in about 2 s, half a second of rest. Joins on to mo3b_yank (stays) without a cut as mo4b did; mo4_empty follows with a cut. Real motion blur (`quick=`).

## For everybody

Small pictures first (480 x 270, all neighbouring pictures of quick movements on a sheet). Then a small preview (`film.py preview ID step=1 w=854 h=480 spp=6 blur=1`). Full HD only when the lead says so (MOON: straight after your own check). Push to your own branch film/.., never to dart-v1. Do not send anything to the student.
