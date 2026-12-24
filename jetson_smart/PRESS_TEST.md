# When do you press? A test without a rover

**The question:** you see only the rover's picture. Do you press the button in time before soft ground? We *guessed* yes for bare spots in green, and *calculated* that you have 10 to 15 seconds. Nobody has tried it.

**You need:** two people, a phone, a stick, the Jetson. The webcam's cable is too short for a garden, so the phone films and the Jetson shows the film. Ask before you dig in a lawn.

## Second person: get it ready, the presser must not look

1. **Ten patches, 1 m long, as wide as the picture.** They only have to *look* right:
   - **Kind 1, four times:** a bare spot in green. Spread soil on the grass.
   - **Kind 2, four times:** other ground without green, for example sand on soil.
   - **Kind 3, two times:** looks like the rest. Loosen a bed and rake it smooth again.
2. **Three traps for the eye:** a wet spot, a doormat, leaves. Firm, no patch.
3. **Gaps by dice:** 2 m plus as many metres as the die shows. Mix the kinds by dice too. Short garden: three walks with 3 or 4 patches each.
4. **Phone on the stick:** lens 40 cm up, sideways, looking a little down. The sky is a thin strip at the top. Film in 1080p.
5. **Walk at 0.2 m/s:** 1 metre in 5 seconds. Lay a tape measure beside the way. Clicks each second, a high one each metre: a metronome on a second phone at 60, or near the Jetson `start.py watch`.

## Presser: watch the film, once only

The second person puts the film into the Jetson's home folder and calls it `film.mp4`.

```bash
python3 ~/GrappStar/jetson_smart/start.py watch --camera ~/film.mp4
```

**SPACE** when you would set a screw: soft ground is coming. Don't press "to be safe", that counts against you. **s** if you think you are stuck. The bar shows the way since the last screw.

## Second person: play the same film again

Same line. Press **1**, **2** or **3** (the kind) at the moment a patch touches the **lower edge** of the picture. Then type the names of both files, as the program printed them:

```bash
python3 ~/GrappStar/jetson_smart/start.py watch --read FIRST.csv SECOND.csv
```

## What counts

**In time = 2 to 15 seconds before the wheels reach the patch.** Later, and the screw goes into the soft ground. Earlier, and 4 m of line don't reach over it. The program counts this, the presses without a patch, and how many you would hit by luck.

| | Our guess | We were wrong if |
|---|---|---|
| Kind 1, bare spot in green | 95 of 100 | 2 or fewer of 4 in time |
| Kind 2, other ground | 60 of 100 | 0 of 4 |
| Kind 3, looks like the rest | 5 of 100 | 2 of 2 |
| Presses without a patch | 1 in 20 m | 8 or more on 65 m |
| Time before the patch | 10 to 15 s | the middle one is under 5 s |

If our guesses are right, each of the first four happens by bad luck in fewer than 3 of 100 tests (calculated). **The button is worth nothing if you don't clearly beat the "chance moments" line.** Then set a screw every 4 m.

**Honest:** ten patches and one person show a big mistake, not a small one. You know that patches will come; on a real evening you don't. Best: three people, the same film. Write down every result, also the bad ones.
