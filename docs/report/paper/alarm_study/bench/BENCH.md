# Bench protocol: 20 slip events of your own, scored by `study.py`

**You need:** a toy car with a motor (any), a phone on a stand, a smooth board, a towel, a tray of salt, one green and one pink sticker (about 1 cm), a ruler. No electronics on the car. On the computer: `numpy` and `opencv-python`.

**Once, before filming**
1. Green sticker exactly on the hub of one back wheel. Pink sticker on the same wheel, about half way to the tyre.
2. Measure in mm: hub to pink sticker (**mark**), and hub to the ground (**wheel**).
3. Nothing else green or pink in the picture. Good light. Phone at 60 frames a second, level with the wheel, looking straight from the side, about 1.2 m of the path in the picture. Do not move the phone during a take.

**One take = one film = one event**
1. Start filming, then start the car on the board, at least 40 cm before the soft part. It must drive well for **3 s** or more (the plan asks for 2 s of "came along" first).
2. It drives onto the towel or into the salt and gets stuck with the wheel still turning. Keep filming **2 s** more, then stop.
3. The pink sticker must never go under the salt or behind the towel. If it does, film again with a shallower tray.
4. Do 10 takes on the towel and 10 in salt. Name them `towel01.mp4` ... `salt10.mp4`. Write down every take, also the ones where the car got through: those count for false calls.

**Then**

    python3 bench_film.py towel01.mp4 --mark-mm 16 --wheel-mm 32 --direction right     (once per film)
    python3 bench_score.py FOLDER_WITH_THE_CSV_FILES

`bench_film.py` writes `towel01.csv` with the columns `t_s, wheel_m_s, ground_m, current`, ten rows a second. Wheel speed = how fast the pink sticker goes round the green one, times the wheel radius. Ground way = how far the green sticker moves. The two stickers' real distance gives the scale. `current` stays empty, so only the "half lost" rule is scored. `bench_score.py` imports `../study.py` and does not change it.

**Read before you believe it**
- Look at the printed line "both stickers in ... % of the frames". Under 90 %: fix the light or the colours and film again.
- A sudden stop is scored **late** by definition: the plan counts a call as in time only 1 s or more before the standstill, and "half lost" cannot know a snag before it happens. Salt, where the car digs in slowly, is the interesting half.
- The tools are tested on one drawn film only (`test_bench.py`), not yet on a real one.
- Toy car, towel and salt are not a rover in sand. Report these numbers apart from the field numbers.
