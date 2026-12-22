# 10. Calibration (base)

Where to type the commands: on the bench (ESP32 on the Mac's USB) in the Arduino Serial Monitor. Once the ESP32 is
on the Jetson: `python3 -m grappstar base console` in `~/GrappStar/jetson`. It shows telemetry twice a second and
every event, and sends what you type: a JSON line, or a word with key=value pairs (`reel duty=0.3 until=stop`,
`set key=limit_n val=40`), or a bare `stop` / `estop` / `status`; `quit` ends. Only one program may
hold the serial port: stop the operator page and the grappstar service first (`sudo systemctl stop grappstar`).
Never move the USB plug with the battery in. On the rover, where CALIBRATION.md says "battery unplugged" only so
you can touch a contact while reading `sw`, pull the fused motor plug instead (lead #2: motor dead, ESP32 and Jetson
still powered).

Sections 1 to 3 are done on the bench with the bare motor, right after the bench test part 1 (section 11.1). **Section 3b comes in the
assembled base, before the first draw**: five minutes that teach it the friction and the cam. The pull on the line
(section 4) needs a luggage scale and a bungee cord or strong rubber bands, and must be done before the first tow. The limit of the draw (section 5) and the look at the shot
(section 6) go with the first draws and shots (BENCH_TEST part 2, C). The values stay in the ESP32. Until the pull is calibrated the base uses a guess
from the physics model and the operator page refuses to tow.

@include firmware/base/CALIBRATION.md
