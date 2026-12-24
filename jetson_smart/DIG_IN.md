# How fast does a wheel dig in?

Our early warning is worth something only if digging in takes long enough. **Nobody has measured that for a small rover like ours.** You can: one wheel, one motor, a tin of salt, your phone, about 30 minutes (a guess) once evening D is done.

*To print: `DIG_IN.pdf`, one page.*

![One wheel in the salt tin](pictures/7_dig_in.png)

**You need:** from the [wheel test](../docs/next_version/wheel_test/WHEEL_TEST.md): one 4 cm wheel, tin with salt, guide, thread, paper cup, coins. **The board and motor of evening D** (`firmware/set_before/EVENING_D.pdf`), finished and tried: the cork comes off, the wheel goes on. Also: 2 nuts M3, a 30 cm ruler, a pencil, an eraser, tape, kitchen scale, `DIG_IN_DOTS.pdf` printed at 100 %.

**Safety:** the motor runs at 8 V from the board of evening D, **never straight from the battery. An adult is there. Battery out before a hand goes to the wheel.** Glasses on. Keep salt away from the boards: on a book beside the tin, not over it, the battery on another chair. Hair tied back. Battery card first.

**Build, 10 minutes**

1. Wheel on the end of the motor's threaded shaft, one nut on each side, the deep hole towards you. The shaft must not stick out. Glue the paper with the blue and red dot flat on it.
2. Tape the motor across under the end of the ruler. The other end of the ruler lies on the rim of the tin. **Now it would tip over sideways.** So tape a pencil across on top, with a bit of eraser under it: one end right above the wheel, not touching it, the other end just resting on the side rim. The coins go on the pencil, right above the wheel. **Wheel on the scale, both other ends held as high as the rim: 47 g.** That is one wheel of a 3 kg rover, made small (calculated).
3. Two green dots level on the side of the tin. Phone on something firm, 40 cm away, at the height of the wheel. Slow motion, lamp on. Nothing else red, blue or green in the picture.

**Film, 15 minutes.** Before each run: stir the salt loose, smooth it, wheel at the back wall.

4. Battery in last. In the window of evening D press **wheel**, then HOLD **forward**. Let go: it stops. Wrong way round? Use the other button. The turns there stay at 0.0, the film counts them. "It turned too hard": something rubs. Battery out, look.
5. Thread from the motor over the guide to the empty cup, hold **forward**. Rolls through to the end? 2 g of salt more. **Find the cup with which it just digs itself in.** We guess about 10 g, cup included. Write the grams: ______
6. With this cup: **three films.** Run it until the wheel has turned on the spot for about 2 turns. Then three films with 4 g more.
7. **Does it come back?** Film again. Let go as soon as it slows down. Stop the film. Battery out, cup off, hands away, battery in, press wheel, HOLD **back**: does it come 5 cm back? Three tries, yes or no: ______ The film tells how many turns it had slipped.

**Let the Jetson read it** (films of the same cup together)

```bash
python3 ~/GrappStar/jetson_smart/start.py digin --film one.mp4 two.mp4 three.mp4
```

You get the curve, the **seconds from the first slip to stuck**, and at 0.1, 0.2 and 0.4 m/s: warning in time, YES or NO.

**What we expect** (simulated with a made-up, even curve, rover wheel 10 cm)

| Turns from the first slip to stuck | The program stops the wheels in time | A person does |
|---|---|---|
| under 0.5 | never. **Then the early warning is worth nothing** | never |
| 0.5 to 1.1 | at 0.1 m/s | at 0.1 m/s, only from 0.9 on |
| 1.1 to 2 | up to 0.2 m/s | at 0.1 m/s, up to 0.2 from 1.6 on |
| over 2 | up to 0.4 m/s | up to 0.2 m/s, 0.4 from 3.5 on |

Our guess: 0.5 to 3.5 turns. A mini rover of others needed about 3.5.

**What should the rover do then? Stop, and back at once.** Stopping alone only keeps it from getting worse. 20 cm back take about 9 s: 1 s wait, five pushes of 4 cm, a look after each. By our sums (0.2 m/s, stuck after about 1 turn) that works in 80 of 100 cases with smooth wheels, but only in **14 of 100 with ribs**: there drive 0.1 m/s or slower and have a rope ready. **Step 7 is worth more than these sums.**

**Honest:** one small wheel in salt is not a rover in sand. It counts turns, because they stay the same for small and big (calculated), but grains don't shrink. The cup pulls evenly, a real soft patch comes suddenly: **your number is the friendly case.** The reading was tried only with made-up films (shake, dim light, covered dots). Later it also reads a bigger wheel (add --wheel 95 --dot 32).
