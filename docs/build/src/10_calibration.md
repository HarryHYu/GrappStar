# 10. Calibration (base)

Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set key=limit_n val=40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. On the rover, where CALIBRATION.md says "battery unplugged" only so
you can touch a contact while reading `sw`, use the motors-safe state: lead #2's XT60 out (wiper dead, ESP32 and
Jetson still powered).

Do it after the base is assembled and wired, springs off, before test stage 4. The bench test (section 11.1) comes
first, on the bench (order of work step 7). The tension calibration with the luggage scale (MEASURE_LIST G9) needs
the line on the reel; the cock checks need the springs (test stage 5). The values are stored on the ESP32. The D51
tension law starts from params (k 11.7 N per A at the full spool, offset -1.5 N) until you calibrate it.

@include firmware/base/CALIBRATION.md
