# The project film: every shot, exactly

About five minutes, full HD, 24 pictures a second, for YouTube. Funny **and** informative. Low poly toy people, everything else realistic. The student speaks over it later, so the picture has to tell the story without words. `python3 timeline.py` prints the clock; **only that file decides lengths.**

## Rules for every helper

1. You write only your own two files: film_NAME.py (scenes) and over_NAME.py (what is written on the picture). Shared files (`toon.py`, `scenes.py`, `anim.py`, `film.py`, `worlds.py`, `timeline.py`, everything one folder up) stay as they are. Is one of them wrong, or do you need more? Put a changed copy of the function into your own file and say so in your report.
2. Look at `film_moon.py`, shot `mo3_yank`: a rough example that uses everything (poses, floppy rope, dust, camera, blur). Read `anim.py` whole, it is short. The people and props: `toon.py`, the sample scenes: `scenes.py`, samples of how it should look: run `run.py`.
3. **Every picture depends only on its time,** never on the picture before. Many machines render pieces of the same shot. All chance comes from fixed seeds.
4. **Look at it, really.** `film.py test ID n=16`, then open the sheet and look at every picture like a strict viewer: does a foot, a hand or a rope go through something? Does something float, jump, or stand still like a doll? Is a face hidden? Does it read in one second? Is it funny? Then fix, again and again. Also look at 6 neighbouring pictures in a fast bit (`from= to=`), and at two or three full HD pictures (`film.py render ID from=100 to=100`).
5. Good animation: wind-up before every big move, going a bit too far and coming back, never two things starting at the same moment, holds of half a second so that the viewer can laugh, eyes move before the head, the head before the body, blinks. Nobody stands like a statue: breathing, small sway. Weight: heavy things start and stop slowly. On the Moon things fall slowly (1.62 m/s2), dust flies in clean arcs, nothing swirls, and there is no sound.
6. The dart, the launcher and the rover are our real drawings (`gs_models.py`, `outside2.py`, recipes in `films.py`, `shots.py`). Their shape, colours and way of moving stay true: arms, leg and drills turn only round their real axes. The left drill has a left-hand thread, the right one a right-hand thread; `mission.py` knows which way they turn. The dart's **soft orange nose is in front**, the rope leaves at its tail.
7. Speed: full HD must take **under 40 seconds a picture on 4 cores with 16 samples**. Set `spp`, `noise` in `@shot(...)`. One heavy program at a time on your machine. No command in the foreground for longer than 100 seconds.
8. Writing on the picture: Liberation Sans, white, thin dark edge, large enough for a phone (at least 40 pixels high in full HD, small print 26). At most three labels at once, none on top of another or on the part it names. Only the words given below, nothing invented. No long dashes. Numbers only from this list.
9. Never write or show that something was built, thrown, tested or works. "by our sums", "simulated", "in this animation". No real person's face, no NASA logo. No names of the students, no school. No model name of an AI in any file or commit.
10. Hand in: push your branch with your files, and with the small film preview_ID.mp4 from docs/media/film/parts/toons for each of your shots (`film.py preview ID`, that folder is ignored by git, so `git add -f`). Nothing over 20 MB. **Do not render the whole shot in full HD** before you are told to.

## The man

One man, three outfits: pirate, farmer, astronaut. Vain, sure of himself, unlucky. He never speaks. Scale: `G3` of `scenes.py` on the Moon (he is about half a metre high, the toy size that fits our 0.5 m rover); the boat scene has its own scale.

## Eye flights

`eye_flight(cam, actor, u, far, tgt, lens)` from `anim.py`: u = 0 is the black of his pupil, u = 1 the camera of the scene. It lasts `EYE` seconds (40 pictures), u runs 0 to 1 (or 1 to 0) through `lin`. The **first 5 and last 5 pictures** of a joined shot stay at u = 0: there the two scenes are blended into each other. Before a flight he turns his head and looks at the camera.

## Act 1: Spirit (helper SPIRIT)

Everything is seen **through the eye of the NASA rover Spirit** (dark round edge, a little grain, small text top left like a camera display: name, day). Real photos where they exist, moved gently (slow push, small shake when it drives); recreated pictures carry a small "recreated". It is a being, we feel for it. The photo credit stands small at the bottom right of each photo.
Samples: `spirit.py`. Real photos, free with credit: first colour photo PIA04995 (NASA/JPL/Cornell), sunset PIA07997 (NASA/JPL/Texas A&M/Cornell), belly PIA12102 (NASA/JPL/USGS). Look for a few more on science.nasa.gov (photojournal): the rover being built (no recognisable faces), the launch, its wheel tracks, the hills (Husband Hill), its dusty solar panels. Write every photo's number, credit and page into PHOTOS.md. The photo files do not go into git: a small script get_photos.sh fetches them.

| Shot | What we see | Words on the picture |
|---|---|---|
| sp1_wake | Black. Wind. A lid opens a crack, closes, opens (soft edge). Blurred, then sharp: the first colour photo. It looks left, right | MARS, JANUARY 2004 / then: Built to last three months. |
| sp2_made | Its memories, hard quick cuts, each about 1.5 s, with a white flash like a slide projector: built by many hands, the rocket (10 June 2003), 487 million km of black with stars, the landing (jolt, bounce, bounce) | 3 years of work* / 487 million km / $1,080,000,000 counting up very fast, under it small: for two rovers, all years of driving included. *Check every number with a source; what you can not prove is left out |
| sp3_happy | It drives: wheel tracks, rocks, hills, happy small jumps of the picture; the day counter flies past DAY 90 (it flashes green, a tiny "ping") and does not stop; the real blue sunset | It lasted six years. |
| sp4_stuck | The counter slows and stops at DAY 1,899. The picture jolts, tilts, sinks a little. Wheels spin (sand sprays past the lens, recreated). Then the real blurred photo of its belly | Then it got stuck. / It even looked under its own belly. |
| sp5_alone | The same view for months: shadows run round, days flick, picture gets darker, dustier, colder. A tiny move, "34 cm", hope. Then winter | On its last ten drives it finally moved. 34 cm. / Then winter came. (check both sentences with a source, correct them if wrong) |
| sp6_dark | 22 MARCH 2010. It looks up at a weak sun. The lid droops, opens halfway, closes. Black. After a second, small: | "Spirit?" / NASA kept trying for over a year. |
| en2_back | (end of the film, 6 s) Black, as in sp6. A squeak: somebody wipes the glass from outside with a cloth, a bright hole gets bigger, the lid flickers open: the little green Martian (`K.alien`) with a cloth, very near, looks in, tilts his head, waves with three fingers. recreated Mars behind him (`scenes.mars_air`). Warm and funny. | none |

Never say that we could have saved Spirit.

## Act 2 and 3: pirate and cart (helper PIRATE)

Start from `scenes.pirate_sea`, `scenes.cart_field`.

| Shot | What we see | Words |
|---|---|---|
| pi1_stuck | Bright sea, tiny boat, no wind, sail hangs. The pirate blows into his own sail, nothing. He looks at the camera, one eyebrow up: an idea | Sailors solved this ages ago. |
| pi2_throw | He swings the anchor round and round (the boat sways the other way), throws, watches it fly, splash far out (drops, ring on the water), rope runs out over the bow | none |
| pi3_pull | Rope goes tight with a jerk, he nearly falls, then pulls hand over hand and glides along, very smug, chin up. Turns his head to the camera: eye flight into his pupil (last 40 pictures) | It's called kedging. |
| ca1_cart | Out of the same eye: he wears a straw hat and stands on a wooden cart in the mud. He throws the anchor off screen, pulls: it slides back through the mud towards him (he is proud), then it **snags**. The cart jerks forward, the hat stays in the air for a moment, he stumbles, one foot up, nearly falls off (sample `cart_field`), catches himself, looks at the camera, embarrassed. Eye flight in | Works on land too. / Mostly. |

## Act 4: the Moon (helper MOON). One take, no cut, until the end of act 5

World: `worlds.moon_day()`. The camera moves slowly and never cuts; `mo4_empty` ends exactly at `worlds.HAND`.

| Shot | What we see | Words |
|---|---|---|
| mo1_noair | Out of the eye: he stands on the empty rover in a space suit, **no helmet**, cheeks puffed, eyes wide. Realises. Looks left, right. The helmet floats past behind him, he turns the wrong way (twice), grabs it, plop on his head, visor fogs up for a moment, breathes out, shoulders fall | none |
| mo2_throw | Sure of himself again: swings and throws the anchor. It flies far in a slow high arc, lands without a sound, dust in clean arcs. He pulls: it comes back through the dust, no grip at all, a long furrow. Pulls again. He looks at the camera | No water. No mud. No grip. |
| mo3_yank | Feet against the edge of the rover, wind-up, he yanks with everything. The anchor and he fly **at each other** (he slower, the light anchor about three times as fast), pass each other in slow motion, face to anchor, his eyes follow it, his head turns; he leaves the picture on one side, the anchor on the other, the rope after it (he let go) | in the slow motion, small: Newton's third law. |
| mo4_empty | Dust settles. The empty rover. The footprints. Silence. The camera goes to `HAND` | Nobody's up there to throw it anyway. |

## Act 5: the build (helper BUILD). Same take

Starts at `worlds.HAND` in `worlds.moon_day()`, the rover empty.

| Shot | What we see | Words |
|---|---|---|
| bu1_dart | Out of the dark behind the camera the parts of the real dart glide in and click together one after the other in front of the rover (`shots.dart_exploded`, `EXPL`, `split_small`), camera close. Each label comes **when its part clicks in** and leaves before the fourth one | Frame: takes all the force / Two drills: dig it in / Leg: flips it the right way up / Soft nose: takes the landing / Camera: looks out of the nose / Brain and radio: talks to the rover |
| bu2_launcher | The launcher the same way (parts and order: `films.i_build_launcher2`, `build_plan.py`): plate, rail, springs, motor, gears, rope drum. The dart slides into the rail from the front, click | Springs: throw it / Motor: pulls the springs, then the rope / Rope drum |
| bu3_drop | The whole machine hangs above the rover, half a second of nothing, drops, **thunk**: wheels bounce, dust in a ring. The camera goes round it, low, like in a car advert | GRAPPSTAR (large, clean) / small: an anchor that throws itself |

## Act 6: Earth

A paddock, evening sun (`E.sun_sky(292, 17, 4.4, 1.0)`), meadow `films._meadow2`. **Real recipes to start from: `films.py` (`a_draw2`, `b_shot2`, `c_flight2`, `d_righting2`, `e_drills2`, `f_pull2`, `g_home3`).** The rover (`outside2.Rover`) with the launcher on it. Nothing in this act is played for laughs except where noted. A line "Computer animation. Nothing has been fired yet." is put over acts 6 to 8 at the end by the join program, bottom left: **leave the lowest 8 % of the left half free.**

Helper LAUNCH (everything beside the rover):

| Shot | What we see | Words |
|---|---|---|
| ea1_stuck | The rover drives in, front wheels sink, all wheels spin, soil flies, it digs itself in to the axles and stops. Sigh: it sags 5 mm | First it has to work here. |
| ea2_aim | View of the camera on the base (slight fish eye, thin display lines): someone's finger taps a spot on the ground in the picture (a white ring), a line grows to it: 4.8 m. A strip straight ahead is checked, stones red, soft soil green. Then outside: small nod of the camera housing | You tap a spot. / 4.8 m / small: It only looks straight ahead. A bigger one would sit on a turntable. |
| ea3_shot | Close: the crank pulls the sled back, the springs get long (about 4 s, `a_draw2`). Hold. Then slow motion: hook lets go, the dart leaves the rail, the rope runs out in loops | 14.8 J, about a cricket ball at 50 km/h (check: 0.16 kg, 13.6 m/s) / 7.2 m/s (26 km/h) |
| ea7_pull | Rope tightens slowly, a small number counts the pull (0 to 4 kg), wheels turn slowly along, the rover climbs out of its hole and rolls | Pull: up to 4 kg / Wheels help. / on a good day: see ea6 |
| ea9_home | The dart comes home over the ground, is lifted over the roller, slides down the rail, click (`g_home3`, second half) | Ready for the next one. |

Helper FLIGHT:

| Shot | What we see | Words |
|---|---|---|
| ea4_flight | With the dart through the air in slow motion (0.9 s of flight stretched), then **through its own camera**: the ground comes nearer, dots appear on stones and tufts and turn into a map that grows at the side | Its camera draws a map as it flies. |
| ea5_flip | Lands, hops, lies on its back like a beetle, half a second of shame, the leg swings out and pushes it over (`d_righting2` is that landing; new camera angles welcome) | Landed on its back? / 1,409 of 1,410 simulated landings got up again. / small: on smooth ground |

Helper DRILL. **The most important scene of the film.** The first version was bad: the dart lay still and the drills went through the ground like ghosts.

| Shot | What we see | Words |
|---|---|---|
| ea6_drill | The ground is cut open like a cake in front of the dart (see `p_drill_cut`, `drillcut.py`), so that one sees the drills in the soil. The two arms swing down until the drill tips touch; pushing on, they **lift the dart's tail (check which end) so that the dart stands up on its drill tips**; the drills start to turn, slip a little, crumbs, then bite. The rope gives light tugs from behind, about one a second, 1 cm each, the line quivers and each tug helps the tips to bite deeper. Slowly the drills screw themselves in, soil comes up the thread and heaps up round the holes, and the **body is pulled down with them** until it lies flat and tight on the ground. No part of a drill is ever in the soil without a hole and loose crumbs round it. Depth of a tip = what the turning and the arm angle give (the arms go to about 50 degrees, tips about 46 mm deep). At the end the rope pulls hard once: it holds | Drills in by itself: 9 to 15 seconds. / The rope tugs gently to help. / small: A good day. By our sums it usually stops early, and that is what we test next. |
| ea8_up | The same in reverse: the drills turn back, the body rises out of the ground as they unscrew, stands on its tips, the arms fold in, it lies down on its belly, the holes and heaps stay. The rope starts to pull it away | Then it lets go. |

## Act 7 and 8: Mars, Moon (helper FAR)

| Shot | What we see | Words |
|---|---|---|
| ma1_mars | The same angle as ea3 (side view of rover and launcher), the grass dries, the ground turns red, the sky butterscotch. The little green Martian walks into the picture, sees the machine, freezes, looks at us, runs, hides behind a rock (sample `mars_alien`), only his eyes look over it. Fire. From the side, far away: Earth's throw as a faint dotted bow, the new one goes over it and much further. The dart lands beside the Martian's rock; he looks at it, touches it with one finger, it twitches, he is gone | 4.8 m on Earth / 14 m on Mars / distance = speed² ÷ gravity, small: roughly. Same springs, same dart. Only gravity changed. / small, at the rover: A 3 kg rover feels like 1.1 kg here. |
| mo5_far | The ground turns grey, the sky black. Fire: it flies and flies, over both faint bows (4.8 m, 14 m). Cut: the astronaut lies on his back where he came down, sits up, scratches his helmet, stands up, brushes off dust, **bonk**: our dart, soft nose first, on the visor (sample `bonk`), stars, he falls back slowly | 32 m on the Moon / small, at the rover: A 3 kg rover feels like 0.5 kg here. / after the bonk, small: The rover is lighter there. So is our dart, so digging in is harder. |

## Act 9: the end (helper END)

| Shot | What we see | Words |
|---|---|---|
| en1_size | Studio. The dart beside a toy hand (low poly) and a ruler: 16 cm. Then it stands beside a rover of Spirit's size (own simple model from its real measures, 1.6 m long, 2.3 m wide, 1.5 m high, no logos) and looks tiny. The dart grows to the size such a rover would need. The low poly man stands between them for scale and nods, impressed by himself | This is a small prototype. It hasn't been fired yet. / Bigger rover, bigger anchor: by our sums 3 to 6 kg for one like Spirit (185 kg). |
| en2_back | helper SPIRIT, see act 1 | |
| en3_card | Black, clean card: GRAPPSTAR. Under it the credits | Animation: computer pictures of our real design. Nothing has been fired yet. / Photos: courtesy NASA/JPL-Caltech, with the single credits / a free line for the student |
| en4_anchor | After the credits. The Moon, he has just got up, brushes himself off, sighs, looks at the camera, relieved. Behind him, from the other side, very small, something comes over the horizon. The anchor. It has gone round the whole Moon. He turns his head: whack, both leave the picture. Hold on the empty Moon. Cut to black | 1 hour 48 minutes later / small, at the end: One lap of the Moon at 1.68 km/s. Strong guy. |

## Music and sound (helper SOUND)

All computed by ourselves (`../sounds/lib.py`), nothing downloaded. One tune of our own, four dresses: sad piano for Spirit, accordion shanty at sea, banjo on the cart, **nothing** on the Moon until the helmet goes plop (then only his breath), a slow beat with clicks on the beat for the build, light and tense for the mission, a wobbly space organ on Mars, and the shanty again for the last joke. Room for a voice: music at least 12 dB under it.
