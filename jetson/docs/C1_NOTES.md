# C1 notes for the Jetson side

The contract is `firmware/base/PROTOCOL.md` (always the firmware of the same commit). Read that for commands, replies, telemetry, events and
faults. This file only holds what the Jetson side adds: how `comms/base.py` (BaseClient) and `comms/mock_base.py` (MockBase)
implement it.

## BaseClient (comms/base.py)

- One reader thread, reconnects by itself, replies matched by `id`. A reply with `id: null` (`BAD_JSON`, `TOO_LONG`)
  goes to the oldest command still waiting (the base answers in order).
- 256 bytes is a legal line (the newline not counted); `cmd()` raises ValueError only above 256.
- `HELLO` = the base restarted: every command still waiting fails with `BaseError(err="BASE_RESET")`, and a
  `wait_event` in progress raises the same.
- `wait_event(names, ...)` raises BaseError for a `FAULT` (err = fault code), an `ABORTED` (err `ABORTED`, the event in
  `.reply`) and an awaited event with `ok: false`. Switches: `fail_on_fault`, `fail_on_abort`, `fail_on_not_ok`.
- **Keep-alive.** With `keepalive_s` set (the App and the command line use 2.5) a thread sets `host_timeout_s` on the base after
  every (re)connect, asks `status` once, and sends a `ping` when nothing else went out for a while. If this program hangs or is
  closed, the base stops its motor by itself. A script that sends one line and exits therefore stops the motion it started:
  the `base cock / fire / tow / retrieve` commands stay until it has ended.
- `springs`: the number of launch springs the base is set to, from `status` and from `set springs`. The App and the mission pick
  the shot table with it.
- Helpers: `cock()`, `arm()` (returns the token), `fire(token)`, `reel(duty, max_n, until)`, `tow(max_n)`, `retrieve(...)`,
  `creep(slack_m, max_n)` (without arguments: the keep-alive of a running wind-in), `jog(dir, ms)`, `cal(what)`,
  `cal_rest(force)`, `cal_seated()`, `set(key, val)`, `get(key)`, `safe_stop()`.

## MockBase (comms/mock_base.py)

- Same commands, refusal codes and their order, events and fields, telemetry keys and order, states and phases as
  `base_logic.h`; `tests/test_base_realsim.py` runs the same probes against the real firmware logic (`tools/basesim`).
- Its numbers come from `firmware/base/grappstar_base/params_gen.h`, so one run of the generator moves both.
- Telemetry 10 Hz, 20 Hz while moving, in real time; the mechanics run on `time_scale`. Both watchdogs of the base (host 2.5 s,
  wind-in 1.5 s) stay in real time, because they watch the program and not the mechanics.
- Test hooks: `fail_next[cmd] = code`, `ignore`, `silent`, `inject_fault(code, present=False)`, `time_scale`, `received`,
  `world` (dart seated, flying, free or anchored, loose line, `on_fire`), `connected_pair`, `serve_pty`.
- Simplified: no play and no gear teeth inside a draw step, the pull comes from the World model (anchored: loose line first,
  then a steep rise).
