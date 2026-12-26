# People and props for the project film

Low poly people, boat, cart, anchor, helmet and alien, made in Blender by code. The dart, the launcher and the worlds around them come from the film library one folder up, so they are our real drawings. **Computer pictures only, nothing here is tested or filmed.**

| File | What it does |
|---|---|
| toon.py | the man in three outfits (pirate, farmer, astronaut), his poses, the alien, boat, cart, anchor, helmet, rope |
| scenes.py | the sample scenes: three, props, pirate_sea, cart_field, moon_gasp, newton, bonk, mars_alien, build_moon |
| run.py | one picture: `python run.py SCENE NAME.png 1920 1080 40` |
| clip.py | the camera flight out of or into his eye: `python clip.py sea out 40 1280 720 12` (sea, cart or moon) |
| labels.py | puts labels on the build picture and says if one covers another label or a part. Needs out/labels.json, which build_moon writes |
| spirit.py | the rover Spirit's own photos as seen through its eye. The photos are not in this folder; put them in nasa/ |

| **SHOTLIST.md** | the whole film, shot by shot, with every word on the picture and the rules for everybody who helps |
| timeline.py | order and length of all shots |
| anim.py | everything that moves: poses, people, floppy rope, dust, camera, the flight into his eye |
| film.py | renders one shot: test sheet, small preview film, full HD pictures, writing on the picture |
| worlds.py | places that several scenes share |
| join.py | fetches the finished parts, writes on them, joins them with the sound; `python join.py rough OUT.mp4` makes a quick rough cut |
| film_moon.py | the big yank on the Moon, a rough example |

Run everything from inside this folder, after `mkdir -p out`, with the Python that has Blender in it (see ../requirements.txt).

The three photos are free to use with their credit: PIA04995 (NASA/JPL/Cornell), PIA07997 (NASA/JPL/Texas A&M/Cornell), PIA12102 (NASA/JPL/USGS). No NASA logo, and nothing that sounds as if NASA supports us.
