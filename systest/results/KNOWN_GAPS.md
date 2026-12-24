# Known, not repaired: three weak places, each measured once in the simulation

Made by `systest/known_gaps.py`, do not change by hand. Dart program 5.0, launcher program 3.0.8, 24 December 2026. All of it is simulated: no motor, battery or soil.

| Mission | What is measured | Got | Would have to be | State |
|---|---|---|---|---|
| `known_drag20`: the soil lets the dart slide at 20 N, flat and quietly, while the winch tows | seconds until the person is told that something is wrong | 153 s | at most 3.3 s | **known, not repaired** |
| `known_sag`: the battery sags for 3 s in the tow, then it is well again, and the person presses Retry | highest pull on the dart in the tow | 39.6 N | at least 28 N | **works** |
| `known_power_creep`: the power goes for 2 s while the winch winds in and the drills go in | highest pull on the dart in the tow | 10.7 N | at least 28 N | **known, not repaired** |

**Why these numbers:**

- **28 N:** a rover dug in to its axles whose wheels still turn slowly needs about 0.3 times its weight (from guesses, `docs/NUMBERS.md`). 3 kg of rover and 6.6 kg of machine on it: 0.3 x 9.6 kg x 9.81 = 28 N. With dead wheels it would be 122 N, more than the winch may ever pull (50 N).
- **The seconds:** the drills stand 5 cm deep at most. A dart that has slid that far has left the hole that held it. The seconds are the time in which the winch winds in those 5 cm at that pull.

- **What a repair of the power cut would need:** the launcher allows 11.1 N when it does not know how much rope is out, 28 N from 1.3 m of rope on and 40 N from 2.3 m on (its own formula, three springs). So it need not know the length well. "At least 1.3 m are out" would do.
- `known_drag20`: the dart had slid 2.36 m when the person was told. The words: "TOW failed: no LIMIT or SEATED event from the base in 150 s". Do they say that the dart is coming? **No**.
- `known_sag`: faults BROWNOUT; 5.0 m of rope were out, and the launcher knew it. Told as failed: "TOW failed: base refused wait: BROWNOUT. The base is in FAULT: check it, then Retry clears the fault."; "TOW failed: base refused wait: BROWNOUT. The base is in FAULT: check it, then Retry clears the fault.".
- `known_power_creep`: faults none; 4.6 m of rope were out, and the launcher **did not know it any more**. Told as failed: "CHECK failed: the line never got tight at 11.1 N (0.00 m came in, ended: no end of the wind-in): the dart is not holding".
