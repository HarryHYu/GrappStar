# basesim

Firmware-in-the-loop simulator of the GrappStar base station. It compiles the REAL base firmware logic
(`firmware/base/grappstar_base/base_logic.h`) together with the firmware's own physics model (`firmware/base/test/sim.h`:
the wiper motor, the launch train with its lost motion and two one-way clutches, the winch drum with its screw clutch, the
line and the dart, the three contacts, the battery, fault injection), ticks both every 5 ms in real time (or faster) and speaks the C1 JSON-lines
protocol exactly like the USB port: one JSON object per line, replies, telemetry, events.

It builds against the base-3.x firmware (`base/spec/D51.md` v3.0).

## Build

```
make                                  # FW defaults to ../../../firmware/base
make FW=/path/to/firmware/base        # any checkout or `git archive` extract of firmware/base
```

Needs g++ (gnu++17). `make` rebuilds when the firmware headers change.

## Run

```
./basesim [--speed X] [--pty] [--dart-out M | --no-dart] [--anchor-taut-at M] [--snag-at M] [--flight M]
```

| option | default | meaning |
|---|---|---|
| `--speed X` | 1 | simulated time runs X times faster than the wall clock (timeouts in the firmware scale too) |
| `--pty` | off | serve the port on a pseudo terminal; its path is printed as the first line on stderr (pyserial opens it) |
| `--dart-out M` | off | the dart lies out on the line at M m (not in the carriage); default: a dart sits in the carriage, `SW_SEATED` closed |
| `--no-dart` | off | the carriage is empty and no dart is tied on (`SW_SEATED` open) |
| `--anchor-taut-at M` | -1 | anchored dart: the line goes taut when the line out drops to M m; -1 = a free dart |
| `--snag-at M` | -1 | a free dart snags when the line out drops to M m |
| `--flight M` | 3.5 | line out after a shot |

At start it prints `HELLO` (like the sketch) and the firmware prints `BOOT` 60 ms later. There is no saved record, so
the base boots as the firmware does on a new board: `SW_HOME` closed means REST, open means COCKED (unknown count).
The firmware defaults (`k_n_per_a` and `tension_offset_n` from params) match the simulated motor and winch (the plant
derives its drag and path gain from them), as on a calibrated bench; `line_m` is unknown until `set line_m` or
`SEATED`, so the tension estimate reads high (empty drum) until then. Everything else is the firmware default.

## Scenario commands

Lines starting with `#sim ` are handled by the harness and never reach the firmware (on stdin, or on the pty):

| line | does |
|---|---|
| `#sim anchor M` | the dart is anchored: the line goes taut when the line out drops to M m |
| `#sim free` | the dart lets go (no anchor, no snag): it drags home and seats tail first |
| `#sim snag M` | a free dart snags when the line out drops to M m |
| `#sim flight M` | line out after the next shot |
| `#sim load` | the operator puts a dart in the carriage (line straight, no slack) |
| `#sim unload` | the carriage is emptied and the line end is loose |
| `#sim out M` | the dart lies out on the line at M m |
| `#sim set NAME VAL` | set a sim field (below); `true`/`false` accepted for flags |
| `#sim fault NAME VAL` | the same as `set`, reads better for faults: `#sim fault camBroken 1`, `#sim fault extraLoadNm 20` |
| `#sim dump` | writes one `{"evt":"SIM","sim":{...}}` line (under 256 bytes, an event so BaseClient passes it on) with the truth: dart in, line out, line on the drum, seated, tension, peak tension, shots, big gear angle, main shaft angle, drum clutch (1 = in), loose line behind the dart in the carriage, loose line on the ground, loose line at the last shot, dry fires |

Fields: `dartIn`, `slack`, `lineOut`, `onSpool`, `anchorTautAt`, `anchorK` (N per m once taut), `snagAt`, `dragN`,
`looseEnd`, `lineOutAfterShot`, `loose`, `looseAfterShot` (loose line at the landing); faults `extraLoadNm` (stall),
`searBroken` (no release), `springGone` (drive pin sheared), `isDead` / `isIdleV` (current wire off / floating),
`camBroken` (SW_INDEX never closes), `swStuckClosed` / `swStuckOpen` / `swChatter` (physical contact bit masks: bit 0 SW_HOME, 1 SW_SEATED,
2 SW_INDEX), `vbatOverride` (brownout), `vbat0`, `vbatWired`, `reboundMs` (SW_HOME bounce after a release); model
constants `inertiaMs`, `n0rpm`, `cockMaxNm`, `rotorDragNm`, `preloadN`, `pushFrac`. Unknown commands are reported on
stderr. At exit it warns on stderr about dry fires (a release with no dart in the carriage) and shots with the
drum still clutched in.

## Python

`jetson/tests/basesim_transport.py`: `SubprocessTransport` (a BaseClient transport) and
`start_basesim(**scenario) -> (proc, BaseClient)`; `client.transport.sim("anchor 6.5")` sends scenario lines.
`jetson/tests/test_base_realsim.py` runs a whole shot against it, `test_mission_realsim.py` the whole mission.
