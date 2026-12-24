# 8. Flashing both ESP32s

Rules for both boards: battery unplugged (dart: power loop plug out) before the USB cable goes in. Use a data USB
cable. Flash the dart XIAO before it is soldered in.

## 8.1 Base: ESP32-S3 DevKitC-1

@include firmware/base/README.md without Files; When base/spec/params.py changes; Tests on the computer

## 8.2 Dart: XIAO ESP32S3

One library is needed here: Adafruit BNO08x. After the first upload by USB you can upload over WiFi (port "kedge"). On a bare XIAO the `z`
scan finds nothing: 0x40 and 0x4a only appear once the two sensors are wired.

@include firmware/dart/README.md without Files; For arduino-cli users; PC tests; Simulator (Linux, optional)
