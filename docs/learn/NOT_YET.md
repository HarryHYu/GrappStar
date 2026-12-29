# What the machine cannot do yet, seen in the simulation

24 December 2026, dart program 5.0, launcher program 3.0.8. The real programs ran against a pretend machine. **Nothing here was measured on a real one.**

![Three pairs of bars: the dart slides 236 cm before the screen says a word, 5 cm would be allowed; after a power cut 11 N are left, 28 N are needed; after a short battery dip it pulls 40 N, 28 N are needed](fig/not_yet.png "170 mm")

1. **If the soil lets the dart slide, nobody is told in time.** We let it slide flat, at 20 N. The winch went on pulling. The screen spoke after about 150 seconds, when the dart had slid 2.4 m. Even then it did not say "the dart is coming".
2. **It should speak after about 3 seconds.** By then the dart has slid 5 cm, as far as its drills are deep, and has left the hole that held it. This is hard: a sliding dart and a rover that comes free look the same to the winch. Until then a person has to watch the dart.
3. **After a power cut while the winch winds in, it pulls too weakly.** The launcher forgets that 4.6 m of rope are out. To be safe it then pulls with only 11 N. A small stuck rover with our machine on it needs about 28 N (3 kg and 6.6 kg, wheels still turning, worked out from guesses).
4. **A short dip of the battery is no problem in the simulation.** After 3 seconds of low voltage and "Retry" it pulls with 40 N again. A battery that stays weak was not tried.
5. **The biggest question is not in this list:** do the drills get into real soil at all? By our sums past 2 cm somewhere between hardly ever and nearly always in settled, moist garden soil: it depends on how hard the first 5 cm are. A stick and a kitchen scale show which (testkit/push_test).

Where the numbers come from: [the three missions](../../systest/results/KNOWN_GAPS.md). To play them again: `python3 systest/known_gaps.py`.
