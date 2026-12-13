# GrappStar Jetson setup guide

From an empty Jetson Orin Nano Developer Kit to the operator page driving a mission. Written for a beginner: every
command is meant to be typed exactly as shown, one line at a time, and each step says what you should see.

How to read this guide:

- **CHECK:** marks a step that is an assumption nobody has confirmed on this hardware yet (a USB ID, a menu name on
  NVIDIA's side, a supply voltage). Do it, look at the result, and fix this guide if it was wrong.
- `jetson/README.md` is the detailed reference for the software (calibration, re-learning, every command). This guide
  gets you from nothing to a working system and points into the README where it goes deeper.
- `jetson/docs/CODE_GUIDE.md` explains how the code works inside.
- Commands in boxes run in a terminal on the Jetson unless the line says "on the Mac".

**Base station status (8 Dec 2026).** The base is being simplified to the "D51 MVP": one wiper motor that only
cocks, fires and reels, at a fixed 34 degree rail angle, with no aiming and no selector drum. Its mechanism spec is in
`base/spec/D51.md`; the new base firmware and the matching Jetson code are being written right now by another work
stream. Everything below describes the Jetson code as it is on branch `dart-v1` today (written for the D50 base:
USB serial, aim, drum, capstan wraps). Setting up the Jetson itself (sections 1 to 11) does not depend on that.
Section 13 lists what D51 changes for the Jetson.

## Contents

1. What you need
2. Know the board
3. Flash JetPack 6.2
4. First boot
5. Network: home, dart, base and the operator
6. Get the code and install it
7. Plug in the base
8. The cameras (dart video chain and rover camera)
9. Run it: tests, simulator, real hardware
10. The operator page
11. Logs
12. Updating the code
13. D51 MVP base: what changes for the Jetson
14. Troubleshooting
15. Assumptions still to check

---

## 1. What you need

| Item | Why | Notes |
|---|---|---|
| Jetson Orin Nano Developer Kit (8 GB) with its 19 V power adapter | the rover computer | not the old Jetson Nano (2019): that board cannot run JetPack 6 |
| microSD card, 64 GB or more, UHS-1 or faster | the Jetson boots from it | the August setup used a 128 GB card |
| A Mac or PC with an SD card reader | to write the JetPack image | |
| Monitor with **DisplayPort**, or a DisplayPort to HDMI adapter | first boot | the dev kit has no HDMI port. CHECK: a passive DP to HDMI adapter usually works; if the screen stays black use an active one |
| USB keyboard and mouse | first boot | |
| Internet for the Jetson: home WiFi or an Ethernet cable | installing packages | |
| Base station (ESP32-S3 DevKitC-1) and a USB data cable | step 7 | a charge-only cable shows nothing |
| Razer Kiyo X webcam | rover camera | |
| Lockmaner RC832 5.8 GHz receiver, DIGITNOW USB AV capture dongle, RCA video cable | dart video | |
| KEDGE dart (Caddx Ant camera, Zeus nano VTX, XIAO ESP32S3) | the dart | |
| Phone or laptop | operator page | |
| Optional: a second USB WiFi adapter with Linux AP (hotspot) mode | operator hotspot, or the D51 base AP (section 13) | |
| Printed 9 x 6 checkerboard, 25 mm squares | camera calibration (README section 7) | |

Two lessons from August that this guide works around:

- **snap is broken on JetPack 6.2.** Use `apt` for everything, never `snap`.
- **numpy must stay below 2.** pip once upgraded it to 2.x and broke the system packages. The install keeps it at 1.x.

If your Jetson already boots JetPack 6.2 (the August setup did: hostname `GrappStar`, 128 GB card, MAXN SUPER), skip
to section 5.

## 2. Know the board

The Jetson Orin Nano Developer Kit is a small compute module (the part with the fan) on a carrier board.

- **"Super"**: since JetPack 6.2 NVIDIA sells the same board as the "Orin Nano Super Developer Kit". An older dev kit
  becomes a "Super" once it runs JetPack 6.2 and is put in the MAXN SUPER power mode. There is no hardware difference
  to worry about.
- Ports on the carrier board: DisplayPort, four USB-A ports, one USB-C port, Gigabit Ethernet, the DC barrel jack.
- The **microSD slot** is on the underside of the compute module, at the edge, under the heat sink.
- A **WiFi card** is fitted in the M.2 Key E slot. Linux calls it `wlP1p1s0`. The Ethernet port is usually
  `enP8p1s0`. (CHECK both with `nmcli device` on your board.)
- The **button header** (J14, along the front edge under the module) has the power, reset and force recovery (FC REC)
  pins. You only need it for the SDK Manager method in section 3.5.
- Power: on the bench use the supplied 19 V adapter. On the rover the August plan is the 3S LiPo (9.0 to 12.6 V)
  through a barrel to XT60 pigtail. CHECK: confirm in NVIDIA's carrier board specification that the barrel jack
  accepts the full 3S range before the first field run, and that the pigtail polarity is centre positive. The rover
  wiring (barrel lead, RC832 tap, USB cables) is in `docs/build/ELECTRONICS_BUILD.md` section 6.

## 3. Flash JetPack 6.2

The code expects **JetPack 6.2** (Ubuntu 22.04, Python 3.10): `setup/install.sh` prints "JetPack 6.2 ships 3.10" and
`requirements.txt` targets it. Later JetPack 6.x releases should also work but were never tested.

### 3.1 Which method

| Method | Needs | Use it when |
|---|---|---|
| **SD card image** (recommended) | any Mac or PC with an SD card reader | normal case |
| **SDK Manager** | a PC running Ubuntu 20.04 or 22.04 on x86_64, a USB-C data cable | the SD method fails, you want to boot from an NVMe SSD, or the firmware update path below does not work |

SDK Manager does not run on a Mac. With only a Mac, use the SD card.

### 3.2 Check the board's firmware first

A dev kit stores its boot firmware (UEFI) on the board itself, not on the SD card. JetPack 6 images only boot when
that firmware is version **36.x** or newer. A board that left the factory with JetPack 5 firmware (35.x) needs one
extra update round first (3.4).

How to see the version: power the Jetson with a monitor attached (with or without an SD card). The NVIDIA logo screen
shows the firmware version at the top, for example `Jetson UEFI firmware (version 36.4.3-...)`. You can also press
`Esc` on that screen to open the UEFI menu, which shows it. If the board already ran JetPack 6 in August, it is 36.x.

CHECK: NVIDIA moves these instructions now and then. If anything here disagrees with NVIDIA's "Jetson Orin Nano
Developer Kit Getting Started Guide" (developer.nvidia.com, search for that title), follow NVIDIA's guide.

### 3.3 Write the SD card (firmware 36.x or newer)

1. On the Mac, open NVIDIA's JetPack download page (developer.nvidia.com/embedded/jetpack, or the Getting Started
   Guide above) and download the **JetPack 6.2 SD card image for the Jetson Orin Nano Developer Kit**. It is a zip
   of several GB.
2. Install **balenaEtcher** (etcher.balena.io) on the Mac. Open it, choose "Flash from file" and pick the zip (no need
   to unzip it), choose the SD card as the target, press Flash. It writes and then verifies: about 10 to 20 minutes.
   macOS may then say it cannot read the disk: click Eject, that is normal (the card is now Linux formatted).
3. Power off the Jetson (unplug the barrel jack). Push the SD card into the slot under the module, contacts facing
   the module, until it clicks or sits flush.
4. Go on to section 4.

### 3.4 Firmware update path (only if the firmware shows 35.x)

CHECK: this is NVIDIA's published route as of JetPack 6.2; confirm it in the Getting Started Guide.

1. Download the **JetPack 5.1.3** SD card image for the Orin Nano Developer Kit and write it to the card (as in 3.3).
2. Boot from it and complete its first-boot setup (section 4 steps 1 to 4). On the next reboot the board updates its
   firmware by itself (the screen shows a progress bar). Do not unplug the power while it runs.
3. Back in Ubuntu, install the updater for the JetPack 6 firmware and reboot:

   ```bash
   sudo apt-get update
   sudo apt-get install nvidia-l4t-jetson-orin-nano-qspi-updater
   sudo reboot
   ```

   The update runs again during the reboot. When it is done the board may not boot the JetPack 5 card any more:
   that is expected.
4. Power off, write the **JetPack 6.2** image to the card (3.3), boot.

### 3.5 SDK Manager method (Ubuntu PC)

1. On the Ubuntu x86_64 PC install NVIDIA SDK Manager (developer.nvidia.com/sdk-manager; a free NVIDIA developer
   account is needed to log in).
2. Put the Jetson in force recovery mode: power off, place a jumper (or a wire) between the **FC REC** and **GND**
   pins of the button header J14, then plug in the power. Connect the Jetson's USB-C port to the PC.
   `lsusb` on the PC then lists an "NVIDIA Corp. APX" device.
3. Start SDK Manager. It detects the board. Pick JetPack 6.2, the target storage (SD card, or NVMe SSD if one is
   fitted) and let it flash. It also updates the firmware. Choose "Pre-config" to set the user name and password in
   SDK Manager, or "Runtime" to do it on the Jetson's first boot.
4. Remove the jumper after flashing, power cycle, go on to section 4.

## 4. First boot

1. Plug in monitor, keyboard and mouse, then the power. The first boot takes a few minutes and may reboot once.
2. Ubuntu's setup screens ask, in order: accept the NVIDIA licence, language, keyboard layout, time zone (pick your
   own city: log time stamps use it), your name, **computer name** and user name and password.
   - Computer name: `GrappStar` (the README and the Mac's `ssh` line assume it).
   - User name and password: your choice. Write them down. This guide writes `<user>` for the user name.
   - Tick "Require my password to log in".
3. If it asks for the APP partition size, accept the maximum (the whole card).
4. If it offers Chromium, you may skip it. It is a snap and the page works from any phone or laptop browser anyway.
5. When the desktop appears, open a terminal (`Ctrl+Alt+T`) and bring the system up to date (internet needed,
   section 5.1):

   ```bash
   sudo apt update
   sudo apt upgrade -y
   sudo reboot
   ```

6. Power mode: click the NVIDIA power mode menu on the top bar and choose **MAXN SUPER**, or in a terminal:

   ```bash
   sudo nvpmodel -q          # shows the current mode
   ```

   CHECK: the mode numbers differ between JetPack releases (`sudo nvpmodel -m <n>` takes a number, listed in
   `/etc/nvpmodel.conf`). The top bar menu shows the names, so use that. MAXN SUPER makes the board run hotter: keep
   the fan unobstructed on the rover.
7. Optional: `jtop` (CPU, GPU, temperatures, power mode in one screen). It is a pip tool, not a snap:

   ```bash
   sudo apt install -y python3-pip
   sudo pip3 install -U jetson-stats
   sudo reboot
   jtop
   ```

   CHECK: jetson-stats installs with `sudo pip3`. If it ever tries to pull numpy 2, stop and re-check numpy with
   `python3 setup/check_env.py` after section 6.

8. Remote login from the Mac (so you do not need the monitor any more): SSH is on by default in JetPack. On the Mac:

   ```bash
   ssh <user>@GrappStar.local       # on the Mac; or ssh <user>@<Jetson IP>
   ```

   Find the Jetson's IP with `hostname -I` on the Jetson. If `GrappStar.local` is not found, use the IP.

Headless first boot (no monitor): CHECK: NVIDIA documents a serial console on the dev kit's USB-C port for the first
setup. Connect it to the Mac, then `ls /dev/cu.usbmodem*` and `screen /dev/cu.usbmodem<number> 115200` on the Mac
answers the same setup questions in text. A monitor is simpler the first time.

## 5. Network: home, dart, base and the operator

### 5.1 Home network (for installing and updating)

- WiFi: click the network icon on the top bar, pick your home WiFi, type the password. Or in a terminal:

  ```bash
  nmcli device wifi list
  sudo nmcli device wifi connect "<home WiFi name>" password "<home WiFi password>"
  ```

- Or plug an Ethernet cable into your router. It works without any setup.

Do sections 6 (install) and 4 step 5 (updates) while the Jetson has internet. Once the built-in WiFi is on the dart's
access point there is no internet through it.

### 5.2 The links and how each one is reached

| Link | Today (branch `dart-v1`, D50 base) | Address | Software |
|---|---|---|---|
| Jetson to base station | **USB cable** to the ESP32-S3 DevKitC-1 native USB port | `/dev/grappstar-base` (a udev name for `/dev/ttyACM0`) | `comms/base.py`, JSON lines (contract C1) |
| Jetson to dart | **WiFi**: the dart's XIAO ESP32S3 is an access point | SSID `KEDGE`, password `grappstar`, dart at `http://192.168.4.1` | `comms/dart.py`, HTTP GET (contract C2) |
| Dart video to Jetson | analog 5.8 GHz radio, then USB capture | `/dev/grappstar-dartcam` (the capture dongle, often `/dev/video0`) | `video/` |
| Rover camera | USB | `/dev/grappstar-rovercam` | `video/` |
| Operator to Jetson | WiFi (options A, B, C below) | `http://<Jetson address>:8080` | `ui/server.py` |

The base has no WiFi in the D50 firmware: it is reached only over USB. If the D51 base gets its own access point
(as the older single-motor ground station sketch `kedge/fw/gs` did, SSID `GRAPPSTAR-GS` on `192.168.5.1`), the Jetson
needs a second WiFi radio for it, because one radio joins only one access point at a time. Section 13 says what
landed.

### 5.3 Join the dart access point (KEDGE)

The Jetson's built-in WiFi joins KEDGE and stays there. Install first (section 6), then power the dart and on the
Jetson:

```bash
nmcli device                                  # find the WiFi interface, usually wlP1p1s0
nmcli device wifi list                        # KEDGE should be listed
sudo nmcli device wifi connect KEDGE password grappstar ifname wlP1p1s0 name kedge
sudo nmcli connection modify kedge ipv4.never-default yes ipv6.method ignore \
    connection.autoconnect yes connection.autoconnect-priority 10 connection.autoconnect-retries 0
ping -c 3 192.168.4.1                         # replies mean the dart is reached
```

What the second command does: `never-default` stops the Jetson sending internet traffic to the dart (it has none),
`autoconnect` with priority 10 and unlimited retries makes the Jetson rejoin KEDGE by itself whenever the dart is on.
Replace `wlP1p1s0` if `nmcli device` shows another name.

Back to home WiFi for an update: `nmcli connection up "<home WiFi name>"` (names: `nmcli connection show`). With
priority 10 the Jetson goes back to KEDGE whenever the dart is powered.

The dart's access point takes about 4 clients at once. Keep it to the Jetson and at most one operator device.

### 5.4 How the operator reaches the page

The Jetson serves the page on port 8080. Pick one (README section 6 has every command):

| Option | Operator device joins | Page address | Notes |
|---|---|---|---|
| A (start here) | `KEDGE` too | `http://192.168.4.x:8080` (Jetson's KEDGE address: `ip -4 addr show wlP1p1s0`) | nothing to buy; all video shares the dart's small radio. CHECK how well it copes |
| B | Jetson hotspot `GRAPPSTAR-ROVER` on a USB WiFi adapter (`bash setup/hotspot.sh up`) | `http://10.42.0.1:8080` | separate radio for the video |
| C | a travel router plugged into the Jetson's Ethernet | the Jetson's address on the router | most reliable, one more box |

### 5.5 Check that everything is reached

```bash
ping -c 3 192.168.4.1                          # dart over WiFi
python3 -m grappstar dart status               # dart answers with phase, battery, motors (after section 6)
ls -l /dev/grappstar-base                      # base over USB (after section 7)
python3 -m grappstar base ping                 # expect "ok": true
python3 setup/check_env.py                     # lists WiFi links, KEDGE signal, addresses and the page URL
```

## 6. Get the code and install it

### 6.1 Get the code

```bash
cd ~
GIT_LFS_SKIP_SMUDGE=1 git clone <repository URL> GrappStar
cd GrappStar
git checkout dart-v1
cd jetson
```

- `<repository URL>` is the GrappStar GitHub repository address, the same one the Mac uses (on the Mac:
  `git remote get-url origin` inside your checkout). A private repository asks for your GitHub user name and a
  personal access token as the password.
- `GIT_LFS_SKIP_SMUDGE=1` skips the large photo and CAD files the Jetson does not need.
- `dart-v1` is the branch this guide was written against. Use `main` once the work is merged there.

### 6.2 Install

```bash
cd ~/GrappStar/jetson
bash setup/install.sh
```

Run it as your normal user (not with `sudo`): it asks for your password when it needs it. What it does:

1. Checks it is on a Jetson (reads `/etc/nv_tegra_release`) and prints the Python version.
2. `apt` installs `python3-pip python3-numpy python3-serial python3-pytest v4l-utils network-manager`.
3. OpenCV: if `import cv2` already works (JetPack's own build) it leaves it alone; otherwise it installs Ubuntu's
   `python3-opencv`. Never `pip install opencv-python` on the Jetson (no GStreamer, clashes with the system
   libraries, can drag numpy to 2.x).
4. `pip install --user -r requirements.txt` for anything still missing; the file pins `numpy>=1.21,<2`.
5. Adds you to the groups `dialout` (serial ports) and `video` (cameras).
6. Installs `setup/99-grappstar.rules` into `/etc/udev/rules.d/` so devices get fixed names:
   `/dev/grappstar-base`, `/dev/grappstar-base-uart`, `/dev/grappstar-rovercam`, `/dev/grappstar-dartcam`.
7. Warns if `brltty` is installed (it steals CH340 serial ports; `--remove-brltty` removes it).
8. Runs `setup/check_env.py`.

Then **log out and back in** (or `sudo reboot`) so the new groups take effect.

Options: `--no-apt` (skip apt, for example offline), `--service` (start the page at boot, section 9.4),
`--base-serial S` (section 7), `--remove-brltty`. Running it again is safe: every step checks first.

### 6.3 Check the install

```bash
python3 setup/check_env.py
```

Look for: numpy 1.x, `opencv (cv2)` with `V4L2 YES` (and `GStreamer YES` on the Jetson), `pyserial`, groups
`dialout` and `video` yes, and "No problems found" at the end. It never crashes when hardware is missing; it just
reports.

### 6.4 Settings file

`serve` (and the boot service) read `jetson/settings.json` so you do not have to type options. Make it once:

```bash
cp settings.example.json settings.json
nano settings.json            # Ctrl+O Enter saves, Ctrl+X quits
```

| Key | Default | Meaning |
|---|---|---|
| `base` | `/dev/grappstar-base` | base serial port |
| `dart` | `192.168.4.1` | dart address |
| `rover_cam`, `dart_cam` | `/dev/grappstar-rovercam`, `/dev/grappstar-dartcam` | camera devices (`/dev/video0` works too) |
| `fourcc`, `rover_fourcc` | `YUYV`, `MJPG` | capture formats of the dart dongle and the rover camera |
| `rover_size`, `dart_size` | `1280x720`, `720x480` | capture sizes |
| `tow_limit` | 40 | tow tension limit at the dart, N (1 to 55) |
| `drag` | 0.25 | payout brake setting for the ballistics table, N |
| `imu_axes` | `x,y,z` | how the dart's BNO085 sits in the hull (README section 6) |
| `deck_height` | 0.15 | base deck height above the ground on the rover, m (MEASURE) |
| `dart_cam_calib` | `calib/dartcam.json` | dart lens calibration (README section 7b) |
| `dart_hfov_deg` | 135 | lens guess without a calibration |
| `dart_aspect` | `4:3` | picture shape the dart camera sends |
| `dart_video_latency_s` | 0.06 | capture delay (README section 12) |

Command line options still win over the file. A broken file is ignored with a WARNING line at start.

## 7. Plug in the base

**Battery unplugged.** For this step the base runs from the Jetson's USB only. Unplug the battery before any wiring
change.

The base (ESP32-S3 DevKitC-1) and the dart (XIAO ESP32S3) have the same USB ID, 303a:1001, so the Jetson remembers the
base's own USB serial number and only that board gets the name `/dev/grappstar-base`.

1. Unplug the dart's USB cable from the Jetson if it is plugged in. Only the base may be on USB for this step.
2. USB cable from the Jetson to the DevKitC port marked **USB** (not UART or COM). Check:

   ```bash
   lsusb                              # a line with 303a:1001 (Espressif)
   ls /dev/ttyACM*                    # /dev/ttyACM0
   ```

3. Save the base's serial number into the udev rule:

   ```bash
   bash setup/install.sh --no-apt
   ```

   It prints `ESP32-S3 board on /dev/ttyACM0, serial ...` and asks "Is only the base plugged in?". Answer `y`.
4. Unplug the base USB cable and plug it back in. `ls -l /dev/grappstar-base` should show `-> ttyACM0`.
5. Talk to it (stop the boot service first if you installed it: `sudo systemctl stop grappstar`):

   ```bash
   python3 -m grappstar base ping      # "ok": true and the firmware version
   python3 -m grappstar base status
   python3 -m grappstar base monitor   # telemetry about 10 lines per second, Ctrl+C stops
   ```

Only one program can hold the base port at a time (`serve`, `base monitor`, `base console`, `base cmd`). A second one
says "port busy". The base firmware must be built with "USB CDC On Boot: Enabled" (firmware/base/README.md).

## 8. The cameras

### 8.1 The dart video chain

```
Caddx Ant camera (dart nose, analog)
  -> yellow video wire -> HGLRC Zeus nano VTX (in the dart, 25 mW, u.FL antenna)
  -> 5.8 GHz radio
  -> Lockmaner RC832 receiver (on the rover, antenna, its own power)
  -> yellow RCA video out -> DIGITNOW USB AV capture dongle
  -> Jetson USB -> Linux video device /dev/videoN (/dev/video0 when it is the first camera)
  -> udev name /dev/grappstar-dartcam -> grappstar "dart" camera (YUYV, 720x480, 30 fps)
```

Safety: **always screw the antennas onto the RC832 and click the antenna onto the dart's VTX before powering them.** A
VTX powered without an antenna can burn out. Battery unplugged while you wire the RC832 power.

1. Power the RC832 as its label says. CHECK: RC832 units usually take 7 to 24 V, so the 3S pack would do; read your
   unit's label before connecting it (wiring: `docs/build/ELECTRONICS_BUILD.md` section 6, fused tap P8).
2. Connect the RC832 yellow video out to the dongle's yellow video in. Plug the dongle into a Jetson USB port.
3. Power the dart (its VTX transmits as soon as it has power, or when the dart switches the video on).
4. Match the channel: the RC832 and the VTX must be on the same band and channel. Press the RC832 channel or search
   button until the picture is clean. The VTX shows its band and channel with its LED and button (Zeus nano manual).
   Snow means wrong channel, no antenna, or too far.
5. Keep the Caddx Ant on **NTSC** (720x480). CHECK: the camera's menu can switch to PAL (720x576); the software and
   its lens model assume NTSC 720x480 and a 4:3 picture.

On the Jetson:

```bash
lsusb                                          # the dongle: 534d:0021 (MacroSilicon MS210x, verified; some dongles are 534d:2109)
v4l2-ctl --list-devices                        # which /dev/videoN belongs to which device
ls -l /dev/grappstar-dartcam                   # the udev name, -> videoN
v4l2-ctl -d /dev/grappstar-dartcam --list-formats-ext    # look for YUYV 720x480
python3 -m grappstar cameras                   # the software's own view: device, role guess, formats
```

Grab a few frames to prove the chain works end to end (stop the boot service first if it runs):

```bash
python3 -m grappstar snap --dev /dev/grappstar-dartcam --fourcc YUYV --size 720x480 --fps 30 \
    --n 3 --interval 1 --out /tmp/dartsnap
ls /tmp/dartsnap                               # snap_00.png ... open them in the file browser
```

If `/dev/grappstar-dartcam` is missing, the dongle has a different USB ID: use `/dev/video0` (or whichever
`v4l2-ctl --list-devices` shows) for now, and fix the ID in `setup/99-grappstar.rules`, then rerun
`bash setup/install.sh --no-apt` and replug. A UVC device often makes two `/dev/video` nodes: the lower number is the
picture, the other is metadata.

In `serve`, the dart device is `--dart-cam` (settings key `dart_cam`). Example without the udev name:
`python3 -m grappstar serve --dart-cam /dev/video0`.

### 8.2 The rover camera (Razer Kiyo X)

```bash
ls -l /dev/grappstar-rovercam                  # CHECK: the rule expects USB ID 1532:0e06 (verified)
v4l2-ctl -d /dev/grappstar-rovercam --list-formats-ext
```

The software asks the Kiyo X for MJPG 1280x720 at 15 fps (settings `rover_fourcc`, `rover_size`). If the picture
is black or you see "Corrupt JPEG data", try `--rover-fourcc YUYV` with a smaller size: on JetPack the default JPEG
path failed in August, which is why the software always sets the format explicitly.

Then calibrate it (README section 7, about 20 minutes with the printed checkerboard) and, once, the dart lens (README
section 7b).

## 9. Run it

Every command runs from `~/GrappStar/jetson`.

### 9.1 Tests and self test (no hardware needed)

```bash
python3 -m pytest                  # the fast suite; ends with "N passed, M deselected"
python3 -m grappstar selftest      # eight quick checks, PASS or FAIL each, then ALL PASS
```

The fast suite took about 5 minutes on a 4-core PC with 4 parallel workers (results: CODE_GUIDE.md section 10); in
one process on the Jetson expect several times that (CHECK: not timed on the Jetson yet). `bash check_all.sh`
also runs the slow tests against the real firmware simulators (needs `g++`: `sudo apt install -y g++ make`).

### 9.2 The simulator

```bash
python3 -m grappstar serve --sim
```

It prints `GrappStar operator page: http://0.0.0.0:8080/ (SIMULATOR)`. Open the page:

- on the Jetson: `http://localhost:8080`
- from the Mac or phone on the same network: `http://GrappStar.local:8080` or `http://<Jetson IP>:8080`

Everything is simulated: a base that behaves like the firmware, a dart HTTP server on the Jetson itself, a rover
camera view with an orange marker, and a pre-rendered dart flight video. Both views move and the base and dart
panels update. Run a dry mission (README section 8): tap the orange marker (or press Auto target), Preflight, Start
mission, answer each prompt. The simulator runs in real time, so the drum moves and wraps take as long as on the real
base (a whole mission is several minutes). `Ctrl+C` stops it. Options: `--sim-landing sand_dust` (or `bedrock`,
`loose_soil`, `vegetation`, `water_void`) to see a NO GO verdict, `--sim-seed 3` for another flight.

### 9.3 Real hardware

With the base on USB (section 7), the Jetson on KEDGE (section 5.3), both cameras plugged in (section 8) and
`settings.json` made (section 6.4):

```bash
python3 -m grappstar serve
```

It prints `settings from .../settings.json`, then the page address with `(hardware)`. Nothing crashes when a device
is missing: its link shows red on the page and the software keeps retrying. Look at the first lines it prints: they
say which ballistics table, rover camera pose and dart lens it uses, and warn about anything uncalibrated (also in
`runs/system.jsonl`).

Before the first real launch work through README section 9 (first real mission checklist): stop rule, tow limit,
calibrated tension constants, clear area.

### 9.4 Start the page at boot (optional)

```bash
bash setup/install.sh --no-apt --service
systemctl status grappstar          # "active (running)"
journalctl -u grappstar -f          # live log, Ctrl+C leaves
```

The service runs `python3 -m grappstar serve --port 8080` as your user from the `jetson` folder (so it reads
`settings.json`) and restarts it if it crashes. While it runs, do not start `serve`, `base` or `snap` by hand: they
want the same port and devices. `sudo systemctl stop grappstar` stops it until the next boot,
`sudo systemctl disable --now grappstar` removes it from boot.

## 10. The operator page

README section 8 has the full tour. The essentials:

- **STOP** (wiper off now) and **ESTOP** (wiper off, drum to neutral when safe) are always at the top. Keyboard: `Esc`
  is STOP anywhere on the page, `Space` too when you are not typing; holding STOP for 1 s is ESTOP. Know where they
  are before you press anything else.
- Link lights at the top: base, dart, rover camera, dart camera.
- **Mission** panel: the steps, Preflight, Start mission, and the prompt box. The mission stops and asks before every
  big move; after "Base may move" the base is live.
- **Rover view**: tap the target (or Auto target for an orange marker). The target panel shows range, bearing and the
  ballistic solution.
- **Landing zone, Mosaic, Flight**: results after a shot (verdict GO, NO GO or UNSURE with reasons, the aerial map,
  the flight analysis).
- **Manual** (folded): jog the motors, dart keys, decock, unwrap, record.
- A red **LAUNCHER LOADED** banner means the spring is drawn: hands off, press Decock before touching the launcher.

Security: every button press carries a session token the server writes into the page, so other web sites cannot press
buttons. Anyone on the same WiFi can still open the page. For a password start `serve --token <word>` and open
`http://<jetson>:8080/?token=<word>` once on each device. It is plain HTTP, not encryption.

## 11. Logs

| Where | What |
|---|---|
| The terminal running `serve` (or `journalctl -u grappstar -f` for the service) | human lines: steps, warnings, errors, the run folder of each mission |
| Page, Log panel | the last lines of the current mission (or the system log) |
| `jetson/runs/system.jsonl` | app start-up and anything outside a mission (lens, camera pose, ballistics table, warnings) |
| `jetson/runs/<YYYYMMDD-HHMMSS>/mission.jsonl` | one mission: every step, prompt and answer, every base line sent and received, every dart status, results |
| `jetson/runs/<run>/dart_shot0.avi` and `rover_shot0.avi` | the videos of shot 0 (1, 2 for reshoots), each with `.frames.jsonl` time stamps |
| `jetson/runs/<run>/flightlog_shot0.json` | the dart's IMU flight log |
| `jetson/runs/<run>/landing.png`, `mosaic.png`, `flight.json` | the landing report, aerial map and flight analysis |

Each `.jsonl` line is one JSON object with `t` (Unix time) and `kind` (`step`, `info`, `warn`, `error`, `prompt`,
`answer`, `base_tx`, `base_rx`, `dart_tx`, `dart`, `result`, `file`). Quick looks:

```bash
ls -t runs | head                                     # newest run folders first
grep '"kind":"error"' runs/<run>/mission.jsonl        # what went wrong
grep '"kind":"step"' runs/<run>/mission.jsonl         # the steps it went through
python3 -m grappstar replay runs/<run>                # re-run the vision on a recorded mission
```

The page's log link (`/api/log`) downloads the current `mission.jsonl`. `runs/` is not in git and grows with every
mission and recording: copy what you want to keep to the Mac (`scp -r <user>@GrappStar.local:GrappStar/jetson/runs/<run> .`
on the Mac) and delete old folders now and then (`df -h /` shows free space).

## 12. Updating the code

```bash
sudo systemctl stop grappstar         # only if the service is installed
cd ~/GrappStar
git status                            # must say "nothing to commit"; see below if not
git pull
cd jetson
bash setup/install.sh --no-apt        # only if requirements.txt or setup/ changed (safe to run anyway)
python3 -m grappstar selftest         # quick check
sudo systemctl start grappstar        # or: python3 -m grappstar serve
```

- The Jetson needs internet for `git pull`: switch to home WiFi or Ethernet first (section 5.1).
- `settings.json`, `calib/` files you made (`calib/*.local.json`), and `runs/` are not touched by a pull.
  `settings.json` and `runs/` are in `.gitignore`.
- If `git status` lists files you changed on the Jetson by accident, `git stash` puts them aside before the pull.
- If the firmware on the base or the dart changed in the same update, flash it too (firmware/base/README.md,
  firmware/dart/README.md): the Jetson code follows the firmware protocol of the same commit.

## 13. D51 MVP base: what changes for the Jetson

Status on 8 Dec 2026: `base/spec/D51.md` (v1.1) is in the repository; the D51 base firmware is being written; **no
Jetson code has changed for D51 yet**. D51 in short: one wiper motor whose direction picks the job (FORWARD cocks and
fires, BACKWARD reels through a spincast reel), a backstop that keeps a cocked spring cocked while the reel runs, a
rail fixed at 34 degrees (best range about 3.5 m), no selector drum, no aim, no capstan unit. The base sequence is:
cock (with a take-up of the slack), arm and fire, flight, anchor, tow to the limit (default 40 N, cap 50 N at the
dart), release, reel in to about 1.5 m, slow approach until the dart is seated (CODE_GUIDE.md section 12 has the
diagram).

| Today (D50 code on the Jetson) | With D51 |
|---|---|
| Mission steps LAUNCH_MODE, AIM, RAIL_LOW, BASE_NEUTRAL, WRAP, TIDY, FLY_IN, UNWRAP, LAUNCH_READY | gone: there is no drum and no aim. Base commands `mode`, `aim`, `wrap`, `tidy`, `unwrap`, `decock` no longer exist |
| Decock button for a loaded launcher | no decock exists: a cocked launcher is emptied only by firing it with the tether attached |
| Range chosen by the rail pitch from the ballistics table | fixed angle: the range is set by where the rover stands (about 3.5 m) |
| Tow limit up to 55 N | cap 50 N at the dart |
| Base reached over USB serial (`/dev/grappstar-base`) | unchanged: the same ESP32-S3 DevKitC-1 on USB serial (D51.md changes no link; the provisional D51 wiring in `docs/build/ELECTRONICS_BUILD.md` says "the base has no WiFi link"). Should the new PROTOCOL.md add a base access point, the Jetson needs a second WiFi radio (section 5.2) |

Until the Jetson code is updated, use it with the D50 base or in the simulator only. Sections 1 to 11 of this guide
(flashing, network, install, cameras, page, logs) stay the same for D51.

## 14. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Black screen at power on | no DisplayPort signal | use a DisplayPort cable or an active DP to HDMI adapter; check the monitor's input |
| Stuck at the NVIDIA logo or a UEFI shell with a JetPack 6 card | board firmware still 35.x | section 3.2 and 3.4 |
| Etcher fails to verify | bad card or reader | another card (UHS-1, 64 GB or more) |
| `sudo apt` says another process holds the lock | the automatic updater is running after boot | wait 5 minutes and try again |
| A program wants `snap install` | snap is broken on JetPack 6.2 | use apt or pip instructions instead |
| `numpy.core.multiarray failed to import`, "compiled using NumPy 1.x cannot be run in NumPy 2" | pip installed numpy 2 | `python3 -m pip install --user 'numpy>=1.21,<2'`, then `python3 setup/check_env.py` |
| check_env shows two OpenCVs, or `GStreamer NO` on the Jetson | `pip install opencv-python` was run | `python3 -m pip uninstall opencv-python opencv-python-headless`, keep the apt one |
| `Permission denied` on the serial port or a camera | not in groups dialout or video yet | `groups` must list both; `bash setup/install.sh --no-apt`, then log out and in |
| No `/dev/grappstar-base` | serial not saved, cable in the UART port, charge-only cable | section 7; `lsusb` must show 303a:1001 |
| `port busy` | another `serve`, `base monitor` or the service holds the base port | stop the other one (`sudo systemctl stop grappstar`) |
| Dart unreachable (`dart status` fails, no ping to 192.168.4.1) | Jetson not on KEDGE, dart off, out of range | `nmcli device` (is the WiFi on `kedge`?), `nmcli connection up kedge`, power the dart, move closer |
| No internet after joining KEDGE | KEDGE has none, and the built-in WiFi can only be on one network | Ethernet or home WiFi for updates (section 5.1) |
| Dart view is snow | channel mismatch, antenna missing, too far | step the RC832 channel, check both antennas |
| Dart view blue or black | RC832 has no signal or no power, cable loose | check the yellow cable and RC832 power |
| No `/dev/grappstar-dartcam` or `-rovercam` | USB ID differs from the rule | `lsusb`, fix the ID in `setup/99-grappstar.rules`, `bash setup/install.sh --no-apt`, replug; meanwhile use `/dev/video0` |
| Camera black or "Corrupt JPEG data" | format mismatch on JetPack | `--fourcc YUYV` or `MJPG`; check sizes with `v4l2-ctl --list-formats-ext` |
| Camera busy | another program holds it (the service, a second serve, Cheese, snap) | `sudo fuser /dev/video*` shows who; close it |
| Page unreachable from the phone | phone on another network, wrong address, serve not running | phone on KEDGE (A), GRAPPSTAR-ROVER (B) or the router (C); `hostname -I`; on the Jetson `curl -I http://localhost:8080` |
| Port 8080 already in use | service running or an old serve | `sudo systemctl stop grappstar`, or `--port 8081` |
| Page reloads by itself once | the server restarted and the page fetched its new session token | normal |
| Base ping times out | wrong firmware USB mode, or another program has the port | firmware built with "USB CDC On Boot: Enabled"; stop the service |
| Jetson slow or throttling | power mode, heat | top bar power menu: MAXN SUPER; check the fan; `jtop` shows temperatures |

README section 10 has more serial and camera cases.

## 15. Assumptions still to check

- NVIDIA's flashing steps, firmware update path and power mode names (sections 3 and 4): follow NVIDIA's current
  Getting Started Guide if they differ.
- The headless serial console on the USB-C port (section 4).
- The barrel jack input range for the 3S pack and the pigtail polarity (section 2).
- The WiFi and Ethernet interface names `wlP1p1s0` and `enP8p1s0` (section 2).
- USB IDs: Kiyo X 1532:0e06 (verified), capture dongle 534d:0021 (verified 13 Dec; sections 8.1, 8.2).
- RC832 supply voltage, NTSC mode on the Caddx Ant (section 8.1).
- How well option A (operator on KEDGE) carries the video (section 5.4).
- Everything D51 (section 13).
