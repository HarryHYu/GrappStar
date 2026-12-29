# Tonight, 20 minutes: the camera notices that you are stuck

**What you get:** the screen says in huge letters **MOVING**, **DIGGING IN** or **STUCK**. The program *pretends* that the wheels turn; the camera checks whether the ground really goes by. No soldering, no battery, no motor, nothing to buy.

**On the table:** Jetson with monitor, keyboard, mouse; the webcam; a towel with a pattern; two or three books; a lamp. (The laptop stays closed.)

**Open this page on the Jetson itself,** in its web browser, so that you can copy: `github.com/HarryHYu/GrappStar/blob/dart-v1/jetson_smart/TONIGHT.md`
To copy a grey box: press the small **copy** button at its right edge. To paste it into the Terminal: **Ctrl + Shift + V** (not Ctrl + V), then **Enter**.

## 1. Internet and Terminal
Click the top right corner of the screen and choose your WiFi. Then hold **Ctrl** and **Alt** and tap **T**.
**You see:** a window whose last line ends with `$`. · **If not:** find "Terminal" among the programs (the grid button).

## 2. Get the programs (about 30 MB)
```
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
```
**You see:** "1 of 3", "2 of 3", "3 of 3", then **DONE**. · **If not:** `unable to resolve host` = no internet, step 1. A line that starts with `STOP:` says what to type; type it, then this box again. It broke off: the same box again, it goes on.

## 3. Plug the webcam straight into the Jetson, then ask
```
python3 ~/GrappStar/jetson_smart/start.py check
```
**You see:** about ten lines and at the end **READY**. · **If not:** each line with `NO` says what to do. `I see no camera`: pull the webcam's plug, count to 5, another socket.

## 4. Build your "rover"
Towel flat on the table. Books on the towel, webcam on top: **lens about 20 cm above the towel**, looking forward and tipped a little down. Lamp on. Nobody's hands or feet in the picture.
**The books with the webcam are the car. You are its motor.** (A toy car is too low to carry the camera. A big one that can carry the books: put them on it and push that.)

## 5. Start
```
python3 ~/GrappStar/jetson_smart/start.py demo
```
**You see:** after up to 20 seconds the camera picture fills the screen; a few seconds later a **red STUCK**. That is right: the wheels "turn" and nothing moves. · **If not:** `CANNOT TELL` = more light, clean lens, a towel with more pattern. A wrong camera (you see the room from the laptop or another one): end with `q`, then the same box with ` --camera 1` behind it.

## 6. Drive
Push the books slowly and evenly forward, about a hand's width each second.
**You see:** **MOVING**, green, with arrows. · **If not:** push slower; the towel must fill the lower half of the picture.

## 7. Get stuck
Stop pushing, or slow down as if the car were digging in.
**You see:** **DIGGING IN** (orange), then **STUCK** (red) after 2 to 4 seconds. Then cover the lens with your hand: **CANNOT TELL**. It says so rather than guess.

## 8. End, and keep a film of it
Click into the picture and press **q**. To record your next go as a film (about 200 MB a minute), start it like this, end with `q`, and find `tonight.avi` in your home folder:
```
python3 ~/GrappStar/jetson_smart/start.py demo --save ~/tonight.avi
```

**You may say:** "On my table the camera noticed when the pretend car stopped moving." Not: that it works on a real rover or in sand. On a real robot's recordings this warning came in time in 1 of 8 cases ([why](README.md)).

*Tried from a clean folder on another computer with a made film of a towel in place of the camera: steps 2, 5, 6, 7 and 8. Not tried: your Jetson, a real webcam, the WiFi and Terminal keys, the copy button in the Jetson's browser.*
