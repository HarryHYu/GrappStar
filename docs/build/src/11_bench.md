# 11. Bench tests

## 11.1 Base

Part 1 runs on the table with the bare motor, as soon as the electronics are wired. Part 2 is for the assembled base (base stage 5, order of
work step 7). Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set limit_n 40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. In a table a long command stands on two or three lines: type it as ONE line, without a blank.

@include firmware/base/BENCH_TEST.md

## 11.2 Dart

The dart bench tests are in section 6 (`firmware/dart/BENCH_TEST.md` and the dart's order of work, steps 7 and 9).
