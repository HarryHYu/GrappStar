# The project film, second version

The student has seen the first version and said what he wants. This page says what is made new. The old page [SHOTLIST.md](SHOTLIST.md) still counts for everything else: **read its "Rules for every helper" again.** Lengths: `python3 timeline.py`. Names with a **b** are new; a new name so that no old picture can slip in.

## What he said, in short

- The machine is "massive on the rover, a man holding a bazooka". It should be **a man holding a pistol**.
- Explain **every part and every electronic part** by name, above all the orientation sensor.
- **Nobody taps a spot.** The machine scans the ground ahead and picks good ground itself. In flight the dart's camera sees that it is heading for something bad; **the rope pulses, slows it down, it lands short, in a good spot.** All that in one demo on Earth, in slow motion if needed.
- The jump from Spirit to the sailor is random. Link it.
- The yank: no "Newton's third law", **much more dramatic**: slow motion first, then fast, both go flying out of the picture. Then the camera turns to the anchor, zooms out really far until the whole Moon is there, and its round path is drawn.
- The man has **a voice**: he screams after the yank, mumbles, talks nonsense.
- He gets whacked **much harder, like in an action film**: his head gets hit, his body flies.
- The Martian: smaller, quicker, only a joke at the edge. He flickered when he hid. Fix it.
- The Martian and Spirit at the very end: gone. In its place the anchor that comes back, **then** the credits.
- Faults: the helmet goes through his body when he puts it on; brows and face break when the sailor blows.

## Size

The rover is now **2.4 times as big** (`timeline.BIG`), about 1.3 m long; launcher and dart keep their true size. Two ways, `timeline.rover(ID)` says which:

1. **ea2b, ea9b, ma1b, mo5b, mo6:** the rover is really built bigger (`outside2.BIG`, set by film.py; `O2.LIFT`, `DECK`, `R_`, `AXLES` follow by themselves). It grows back and down from the front edge of its deck: the launcher stands at the front. The cameras have to go back and up. The man in mo6 is then `G3 * TL.BIG`.
2. **bu1b, bu2b, bu3b, ea1b, ea3b, ea7b:** the rover, the ground, the hole stay as they were, **launcher, dart, camera post and rope are drawn 1 / BIG as large**, on one empty that is scaled round the front edge of the deck (x = 158 mm, y = middle, z = top of the deck in the launcher's frame). In the picture that is the same. There the grass should be about half as high as before and the clods smaller, so that the rover looks big.

Both must look the same in the end: launcher at the front of the deck, about a third as long as the rover. Look at each other's test pictures.

## Two more rules

11. **Look at every single picture of every quick movement,** not only at samples: a sheet of all neighbouring pictures (`film.py test ID from= to= n=all`). The faults he found were all of one kind: something that is there in one picture and gone or elsewhere in the next, or that goes through something else for five pictures. Anything that appears, disappears or changes shape needs at least 3 pictures to do it, or it is hidden while it does.
12. Shots in which the man makes a sound: write a list `VOICE = {"ID": [(second, seconds long, "what"), ..]}` into your over_ file, e.g. `(2.7, 3.5, "long falling scream, goes away to the right")`. His mouth moves with it (key `mouth`, a few times a second when he talks). Helper SOUND makes the voice from it. He talks nonsense, no real words, apart from "Ha!", "Uh oh", "Oi!", "Noooo!".

13. **Real motion blur for quick movements** (new in film.py): `@shot("ID", .., quick=[(first, last, how many), ..])` blends that many moments into each of these pictures. 4 for a throw or a quick turn, 8 for something that shoots through the picture or a camera that whips round. Your `fr` then gets pictures like 41.25: work with the time, not with `int` lists; chance numbers must not depend on the picture. Slow motion and standing still need none (costs time). In `test` and `preview` only with `blur=1`. It replaces the blur of your own in these pictures.

## The shots

"planned" = the small word `planned` in a thin rounded frame, white at 75 %, right behind or under the line: this is not built yet. It has to be there wherever it is asked for.

### SPIRIT: sp7_still (9 s), new

After "NASA kept trying for over a year." the black opens once more, but not through its eye: **from outside**. A lonely wide picture, dusk on Mars, wind: the rover (the simple model of helper END in `film_end.py`, `bigrover`, 1.6 m) sunk in to the axles, tilted a little, dusty, small in the picture. The camera goes slowly up and away, footprints nowhere, only its own tracks. In the last second it stands **exactly where the boat stands in the first picture of pi1b_stuck** (small, a little left of the middle, horizon at the same height; agree with PIRATE, he sends you his first picture), a soft blend of 12 pictures from red sand to blue sea is made by join.py.
Words: `It is still up there.` / then `Nobody could go and pull it out.` / then `So how do you pull yourself out?`
Small: `recreated`. Never say that we could have saved it.

### PIRATE: pi1b_stuck (5.5 s), and the face

- **First repair his face when he blows** (in toon.py, you may change it: `puff`, moustache, lids, brows; look at `if not p["puff"]`): now moustache and mouth switch over in one picture, the eyes vanish behind the lids, the brows float before the face. Wanted: cheeks swell smoothly out of the face, the moustache stays and is pushed up a little, lips go to a small round o, brows stay **on** the forehead (their place follows the head's shape), lids close no further than half while the pupils stay in sight. The other helpers' scenes must not change when `puff` is 0. Every picture between puff 0 and 1 has to look right. Push that first and tell MOON (his cheeks are puffed in mo1).
- Starts wide: the little boat alone on the flat sea, no wind, the sail hangs: **stuck, just like Spirit.** The camera comes nearer quickly, he blows into the sail, nothing, looks at us, one brow goes up.
- Words: `Same problem, no wind.` / then `Sailors have a trick for that.` VOICE: he blows, pants, "Hm?", "Ha!".

### MOON: mo3b_yank (8 s), mo4b_orbit (10 s)

- **mo3b:** same start as mo3 (it follows mo2, which stays). Feet against the edge, wind-up, he pulls with everything he has, trembling, rope like a string. Then it lets go. **Slow motion (about 2 s):** both lift off towards each other, face pulled long, eyes huge, cheeks flutter, they pass each other nose to iron, his eyes follow it. Then **the time snaps to full speed, faster than real:** he shoots out of the picture on one side, spinning, arms and legs everywhere, screaming; the anchor on the other side, the rope whips after it; dust is torn along, the camera shakes, the rover rocks. **Nobody comes down inside the picture.** No words on the picture. VOICE: straining, "Hnnngg", then the long scream that gets smaller.
- **mo4b:** goes on without a cut. The empty picture holds half a second, then the camera **whips round to the anchor's side** and finds it, already far away, flying flat over the hills, still going, still going. The camera goes up after it, then **zooms out, really, really far**: hills, craters, the curve of the ground, the whole Moon as a ball in black with stars, Earth small behind it. A thin orange line is drawn from a small dot (the anchor, in a small round window like in mo5) **once round the whole Moon**, about three quarters of it by the end of the shot. Moon ball: own surface (noise, craters), no photo. The change from the flat ground to the ball must not be seen.
  Words: small `1.68 km/s` at the dot, then `It'll be back in 1 hour 48.`
- mo4_empty stays as it is and follows with a cut.
- The best action shots breathe: one moment of nothing before (all still, no sound), then everything at once, then one small funny thing after it.

### HELMET (machine render 4): mo1_noair, only the pictures that need it

The helmet comes down through his chest and hands before it sits (about pictures 118 to 175). Find every picture in which helmet, ring, visor, head, hair, hands or arms go through each other. New way: he catches it **beside** him with both hands on its sides, lifts it **above** his head, looks up, pulls it down, plop. The rim passes in front of nose and beard with clear air. Same length, same beginning and end, so that the pictures before and after still fit. Change film_moon.py only where the helmet's way and his arms are described; MOON works in the same file on other lines.

### BUILD: bu1b_dart (30 s). First the size (way 2) for all three build shots, push that at once, BASE waits for it

The student: "literally label every electronic component, everything". Parts come in groups, each group clicks in, **stands still for 2 seconds** while its labels are there, then the next one. Three labels at once, four at the most, big enough for a phone; a thin line to the part, the part itself lights up a little (its edge, or everything else gets darker). For the electronics the camera goes **very near**; the real boards are in the dart model (`inside=True`, `wires=True`; names in film_build.py).

| Group | Labels (large: small) |
|---|---|
| 1 | Frame: takes all the force |
| 2 Power | Two batteries: run the whole dart / Protection board: looks after them / Voltage converter: 5 volts for the brain |
| 3 Brain | Brain and radio: thinks, talks to the rover by WiFi / Orientation sensor: feels which way is up / Current sensor: feels when a drill gets stuck |
| 4 Muscles | Two motor drivers: switch the motors / Two drill motors / Arm motor: swings the drills down / Leg motor |
| 5 Eyes | Camera: looks out of the nose / Video transmitter: sends the picture live |
| 6 Outside | Two drills: dig it in / Leg: flips it the right way up / Soft nose: takes the landing |

After group 6, about 4 seconds for the **orientation sensor**: the finished dart turns over and over in front of us, its shell glassy, only the little sensor board glows, and a small arrow at it **always points up**, whatever the dart does. Words: `Orientation sensor: always knows which way is up.` It stops upside down, the arrow swings to its belly, the leg twitches. Then it is right again.
Check in `firmware/dart/kedge_dart/kedge_logic.h` and `firmware/dart/WIRING.md` that every sentence is true, and correct it if it is not. No type numbers of parts on the picture.

### BASE (machine render 5): bu2b_launcher (19 s), bu3b_drop (6 s)

Starts where bu1b ends (camera, place of the dart: agree with BUILD). Same rules for labels.

| Group | Labels |
|---|---|
| 1 | Rail and sled: guide the dart / Springs: throw it |
| 2 | Motor: from a car's wipers / Gears: first pull the springs, then the rope / Rope drum: 9 metres of rope |
| 3 Electronics (they come in one after the other, the lid of the box last) | Main computer: finds the spot, runs everything / Control board: gives the motor its orders / Motor driver: power for the motor / Video receiver: picks up the dart's camera |
| 4 | Camera: looks ahead / Battery: 12 volts |

The electronics that our model does not have yet: build them simply but right (`docs/build/SYSTEM_ELECTRICAL.md`, `base/`): computer board with cooler, small green control board, motor driver with black cooler, receiver box with two short aerials, battery block. **bu3b:** the whole machine, now small, hangs over the big rover, half a second of nothing, drops onto its front, **thunk**, the rover hardly moves (it is big now), dust ring. The camera goes round low like in a car advert, the machine sits up there like a pistol. GRAPPSTAR / an anchor that throws itself.

### LAUNCH: ea1b_stuck (8 s), ea3b_shot (9 s), ea7b_pull (10 s)

Way 2 for the size. The same scenes as before with the big rover. ea1b: heavier, slower, it really digs itself in. ea3b: the camera starts near on the springs, so that one sees how small and strong it is, and goes back until the whole rover is in the picture before it fires. Words as before; the spring line stays. ea7b: words as before (`Pull: up to 4 kg, by our sums` / `Wheels help.`); wheels turn clearly.

### SCAN (machine render 1): ea2b_scan (11 s), instead of the tap

Way 1 for the size. View of the camera on the rover (slight fish eye, thin display lines as in ea2). **No finger, no tap.** A soft line of light runs over the ground from near to far; behind it the ground is divided into small fields that lie on it in perspective and take a colour: stones and hard ground red, thick grass yellow, soft bare soil green. It thinks (three possible places blink), one stays: ring, line from the machine, `4.8 m`. Quick, clear, looks clever, no made-up numbers on it. Then outside for two seconds: the small camera on its post nods, the rover stands still.
Words: `It scans the ground ahead.` + planned / `Red: stones. Green: soft soil.` / `It picks the best spot itself.` / small: `It only looks straight ahead. A bigger one would sit on a turntable.`
The spot it picks: x = 4.8 m straight ahead. What nobody could see from down there: **behind a low hump, just before that spot, lies a big stone.** Agree on its look and place with FLIGHT.

### FLIGHT: ea4b_flight (16 s), ea5b_flip (8 s)

One flight of 0.9 s, stretched to 16. **This is what he cares about most.** In this order:
1. (3 s) With the dart through the air, very slow, the rope behind it in loops. It rolls a little; for a moment the small sensor inside glows with its arrow that points up: `It feels how it flies.`
2. (4 s) Through its own camera: ground comes nearer, dots, the map grows at the side (as in ea4). A ring on the ground shows **where it is going to land.** The ring lies on the big stone. It turns red: `Stone ahead!`
3. (6 s) Outside, from the side, extreme slow motion: rover small on the left, dart on the right, the rope between them. **The rope pulses:** three short waves run along it from the rover to the dart, one after the other; every time one arrives, the dart is held back a little (a small jerk, it loses a bit of speed), and the ring on the ground jumps back a bit: red, red, orange, **green.** The old way stays as a thin dotted line that ends on the stone, the new one ends before it. `The rope pulses. Every pulse slows it down.` + planned
4. (3 s) It comes down before the stone, on the green ring: `So it lands short, in the soft spot.`

Physics: a rope can only pull back, never push, so it only gets shorter, never longer. The way must be right: free flight with 7.2 m/s, a pull of 1 to 3 N on 0.255 kg for a few hundredths of a second each time; about half a metre shorter. Calculate it in the code and draw what comes out.
**ea5b:** as ea5 (that was excellent, same camera, same movement), only that the big stone lies there, 40 to 50 cm behind it, out of focus, so that one sees: that was close.

### HOME (machine render 2): ea9b_home (6.5 s)

Way 1. The dart comes home to the big rover: over the soil, up by its tail over the front edge of the high deck (it hangs longer than before), over the roller, down the rail, click. Own file film_home.py, copy what you need from film_launch.py. Words as before.

### FAR: ma1b_mars (14 s), mo5b_far (10 s)

Way 1. **ma1b:** the ground turns red as before (that was good). The Martian is only a joke at the edge of the picture: comes in, sees us, freezes for half a second, runs, dives behind a rock: 3 seconds in all, the camera stays with the machine. He must be seen all the way until the rock hides him, and come up again **from behind** it, smoothly, only his eyes. Then the shot, the bows, the numbers as before; the dart lands beside his rock, he looks, pokes it, gone: 2.5 seconds. Words: `A 30 kg rover feels like 11 kg here.` The rest as before (about 5 m on Earth, up to 14 m on Mars, distance = speed² ÷ gravity, without the drag of the rope).
**mo5b:** ground turns grey, fire, all three bows, as before, ends when the dart comes down out of the black sky, still flying. `A 30 kg rover feels like 5 kg here.` The rest as before.

### WHACK (machine render 3): mo6_whack (12 s), new; the hardest blow in the film

Way 1, man = `G3 * TL.BIG`. The second half of the old mo5_far. He lies where he fell, groans, sits up, scratches his helmet, stands up, brushes himself off, turns to us, mumbles something (all this in 5 s, quicker than before). Behind him a tiny light in the sky gets bigger. He sees our faces, turns round, "Uh oh". Then **like an action film:** 1. the dart comes in (time slows down in the last half metre, the soft nose first, it presses the visor in like rubber), 2. **hit:** picture stands for 2 pictures, white flash of 1 picture, 3. the camera jumps with the blow, the head snaps back first, then the shoulders, then the whole body is torn off its feet, 4. he flies away from us spinning, arms and legs loose, four or five metres in a flat bow, hits the ground, bounces, turns over, ploughs a furrow, dust in clean high arcs, 5. one leg stays in the air, trembles, falls down. Then two stars, no more. The visor has no crack and he is all right: thumb goes up. The dart lies there. No blood, no injury, funny.
Words, at the end: `The rover is lighter there.` / `So is our dart, so digging in is harder.` VOICE all the way.
Write the blow as **one function** in film_whack.py that END can use too (body loose, snaps back, flies, bounces).

### END: en4b_anchor (11 s), en3_card stays

Now it stands **before** the credits. `1 hour 48 minutes later`. He has just stuck a little flag into the ground or puts his helmet straight, very pleased with himself, hums. Far behind him something comes over the horizon. The hum goes on. It gets bigger. He notices the shadow, turns round: "Noooo!" The anchor takes him with it: same blow as in mo6 (use WHACK's function), but **both leave the picture** at full speed, the rope whips after them, the scream gets smaller. The empty Moon, the flag wobbles. `One lap of the Moon at 1.68 km/s. Strong guy.` Black. Then the card.

### SOUND

The film is longer and in a new order. 1. New places for everything (timeline.py), new cues for the new shots from the helpers' reports and previews. 2. **His voice**, computed by ourselves or with espeak-ng (package is free, no download of recordings): a funny, throaty little man, nonsense words with the tune of real speech, one and the same voice all the way; screams that fall and go away, grunts, "Hnnng", hums the shanty. Also in the shots that stay: pi2 (throws: "Hup!"), pi3 (pulls: "Heave.. ho"), ca1 (snags: "Whoa!"), mo1 (no air: pressed squeaks, then big breaths in the helmet), mo2. On the Moon his voice only sounds from inside the helmet (dull, near). It has to be good: listen with numbers (spectrum, pitch), compare with how such voices look, make at least three versions of the scream. 3. Blows: deep thump, 40 ms of silence before it, low boom after it. 4. Rope pulses: three twangs. Scan: a soft sweep, small clicks when a field gets its colour, one good tone for the chosen spot.

## Order

1. PIRATE (face) and BUILD (size) push their shared part first, within the first half hour.
2. Everybody: small previews (`film.py preview ID`) with the writing, look at them as in rules 4 and 11, push, report. **No full HD before I have said yes.**
3. After the yes the full HD pictures are divided among all machines.
