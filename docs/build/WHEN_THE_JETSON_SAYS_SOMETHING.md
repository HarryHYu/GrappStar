# When the Jetson says something odd

For the assistant in the chat. The student writes "it says X" or sends a photo of the monitor. State 24 December 2026.

**Answer like this:** one sentence what it means, then **one** line to type, then "tell me what it says now". Never two lines at once, never a list of things to try. The student has the page [JETSON_FIRST.pdf](JETSON_FIRST.pdf) in the hand: use the same words.

**On a photo look for three things:** the line that was typed (is it the one of the page, letter by letter?), the **last** line of the answer, and the words NO, STOP or E: at the beginning of a line. You cannot read a letter? Ask for a photo from nearer. Do not guess a line.

**The best question back:** "Type `python3 ~/GrappStar/jetson_smart/start.py check` and send me a photo of all its lines." It names what is missing.

## Never let him type

| Never | Why |
|---|---|
| anything with `rm`, also `sudo rm /var/lib/dpkg/lock...` | It deletes. Ubuntu itself says about the lock: "Be aware that removing the lock file is not a solution and may break your system." |
| `sudo apt upgrade`, `full-upgrade`, `do-release-upgrade`, the button "Upgrade to Ubuntu 24.04" | It changes the whole system. People reported a [black screen after apt upgrade](https://forums.developer.nvidia.com/t/jetson-orin-apt-upgrade-causes-black-screen/293181) on a Jetson Orin. Nothing here needs it |
| `sudo pip ...`, `pip install opencv-python`, `pip install -U numpy` | It puts a second OpenCV or a too new numpy over the ones of the Jetson. Missing parts come from `install.sh` only |
| `sudo usermod -G ...` | One letter missing, and he is out of all groups, also the one that allows sudo. Use `adduser` |
| `sudo` in front of our own programs, `chmod 777` | Files then belong to somebody else, the next start fails. It hides the fault |
| `git reset --hard`, `git clean` | It throws away what he changed |
| `kill` with a number from the lock message | It stops Ubuntu in the middle of an update |
| flashing the SD card new | Hours of work. Only an adult and only when nothing starts any more |

## The 20 messages

"Exact" means: copied from our program, or found word for word inside Ubuntu's own program on another computer (Ubuntu 24.04, the Jetson has 22.04: small differences are possible). NAME is his user name. **GO** below stands for `python3 ~/GrappStar/jetson_smart/start.py`: always write it out for him.

### Getting the files (get.sh)

**1.** `wget: unable to resolve host address 'raw.githubusercontent.com'` (exact)
No internet. **Next:** WiFi, top right corner. Then the arrow key up, Enter. No line to type.

**2.** `ERROR: cannot verify raw.githubusercontent.com's certificate, issued by ...` (begins like this, the rest differs)
Nearly always the clock of the Jetson is wrong after a long time without power. **Next:** `date` . Wrong day? Wait 5 minutes on the WiFi, then the long line again. Never add `--no-check-certificate`.

**3.** `STOP: this folder is on another branch, an old one or your own. Nothing was changed. Type: mv /home/NAME/GrappStar /home/NAME/GrappStar_mine   Then the same line again. Your own files are then in the folder GrappStar_mine.` (exact)
An old copy of the project. **Next:** the `mv` line it names, then the long line again: 10 MB, nothing is lost. (Before 24 December, 5 a.m. UTC, it named `git checkout dart-v1` instead: that works, but loads several GB.)

**4.** `STOP: a file was changed here, and the newest files touch it too. Nothing was changed. Type: mv ...` (exact), or `STOP: somebody saved own work in this folder (git commit), and there are newer files too.`, or `STOP: your own file ... has the name of a new file of the project.`
He, or a Claude on his Jetson, changed something there. **Next:** exactly the `mv` line. The whole folder goes aside with all his work, and he gets a new one. Then ask what was changed, and carry it over one file at a time. Our printed page still says `git stash` for the first of the three: that works too, `git stash pop` brings the change back.

**5.** `An older try was not finished. It now lies in /home/NAME/GrappStar_old. Nothing in it was changed. Do not delete it: your own files are in there.` and up to 12 names (exact)
Not a fault: the big copy that he broke off. The names are his own files, and perhaps one half-written file of ours. His settings of the operator page and of the lens come along by themselves. **Next:** go on when it says DONE. A Claude on his Jetson must now work in the new folder. `... files here were not the project's own. Copies of them are now in ...`: the same idea, also not a fault.

**6.** `python3: can't open file '/home/NAME/GrappStar/jetson_smart/start.py': [Errno 2] No such file or directory` (exact)
The files are not there, or a letter is wrong. **Next:** `ls ~/GrappStar` . It shows `jetson_smart`? Then it was a typing mistake. It does not: the long line of step 2.

**7.** `bash: pyhton3: command not found`, or `Command 'pyhton3' not found, did you mean:` and a list
A typing mistake. **Next:** the same line again, the arrow key up brings it back. Do not install what the list offers.

### check and demo

**8.** `NO   OpenCV    The part OpenCV is missing or broken. On the Jetson, with internet, type: bash ~/GrappStar/jetson/setup/install.sh   Then start me again.` (exact)
**Next:** `bash ~/GrappStar/jetson/setup/install.sh` . It takes minutes and asks for the password. Then `sudo reboot`.

**9.** `The part numpy is too new for this OpenCV (2.2.6). Type: python3 -m pip uninstall -y numpy   Then start me again.` (exact, the number differs)
Some program brought a numpy that does not fit. An older copy of our files prints 40 lines instead, with `A module that was compiled using NumPy 1.x cannot be run in NumPy 2...`: the same thing. **Next:** `python3 -m pip uninstall -y numpy` . It takes away only the copy in his own folder, Ubuntu's own stays. It then says that numpy is missing? `sudo apt install python3-numpy`.

**10.** `This is not the Jetson's own Python. Type /usr/bin/python3 in place of python3, the rest stays.` (exact)
Another Python (Anaconda, a venv) stands in front. The sign in photos: `(base)` or another word in brackets before the `$`. **Next:** `/usr/bin/python3 ~/GrappStar/jetson_smart/start.py check`

**11.** `NO   Camera    I see no camera on the USB plugs. Pull the webcam's USB plug and put it in again.` (exact)
**Next:** other USB socket, no hub, then GO check. Still nothing: `ls /dev/video*` . "No such file" means that the Jetson does not see the webcam at all: try the webcam on the Mac.

**12.** `NO PICTURE  Cameras found: 0, 1, but none gives a picture. Close other camera programs, then USB plug out and in again.` (exact)
One webcam gives two numbers, 0 and 1, that is normal. **Next:** close browser and "Cheese", plug out, count to 5, in, GO check. Twice the same: `sudo reboot`.

**13.** `CAMERA BUSY  The GrappStar window still has camera 0. Close it.`, or another program `uses camera 0. Close that program.` (exact)
**Next:** close that window. No window there: `pkill -f "grappstar serve"` (our own program says this too).

**14.** `Ubuntu does not let you use the camera yet.` (exact), on the monitor the big words NOT ALLOWED
**Next:** `sudo adduser $USER video` , then `sudo reboot`. `$USER` is typed exactly like that.

**15.** `I find no monitor. Sit at the Jetson's own screen, open a terminal there and type the same line (over ssh it can't work).` (exact)
He typed it from the Mac. **Next:** the same line at the Jetson itself.

**16.** Lines with `[ WARN:0]` or `GStreamer warning: Cannot query video position: status=0, value=-1, duration=-1`
Only a remark, when a picture comes: a live camera has no end, so there is no "position" ([OpenCV forum](https://forum.opencv.org/t/gstreamer-warning-cannot-query-video-position-status-0-value-1-duration-1/14001)). Our GO programs hide these lines; `python3 -m grappstar ...` may show them. `can't open camera by index` in such a line is a real one: go to 11. **Next:** is there a picture? Then nothing.

**17.** The demo always says `CANNOT TELL`. Under it stands the reason, ask for it. `too dark, or no pattern: switch a light on` | `I see too little ground: tilt the camera down` | `the picture never changes: USB plug out and in again` (exact)
**Next:** do what the small line says. The demo says STUCK while the camera stands still? That is **right**.

### Ubuntu

**18.** `[sudo] password for NAME:` and nothing appears. Then maybe `Sorry, try again.` (exact)
Letters stay invisible. **Next:** type the login password, Enter. `NAME is not in the sudoers file` means: this user may not install anything, an adult or the first user of the Jetson must do it.

**19.** `E: Could not get lock /var/lib/dpkg/lock-frontend. It is held by process 2314 (unattended-upgr)` (exact, the number differs)
Ubuntu is updating itself. **Next:** wait 10 minutes, the same line again. Not switch off, not kill, not delete the lock. After an hour the same: `sudo reboot`, once.
Its relative: `dpkg was interrupted, you must manually run 'sudo dpkg --configure -a' to correct the problem.` Somebody switched off during an update. **Next:** exactly that line. And `Temporary failure resolving 'ports.ubuntu.com'`: no internet, as in 1.

**20.** A small window of the desktop.
`System throttled due to over-current`: the Jetson makes itself slower for a moment, it protects itself ([NVIDIA's forum](https://forums.developer.nvidia.com/t/system-throttled-due-to-overcurrent/366646)). Our demo needs little: go on. It comes all the time or the Jetson restarts: is it the Jetson's own power supply? Then a photo.
`Software Updater` or `Upgrade`: **Remind Me Later.** `System program problem detected`: Cancel. Neither has to do with us.

## The demo works, what now?

The first own measurement: [EYE_TEST.pdf](EYE_TEST.pdf), 40 minutes, nothing to solder or to buy. He sends one sentence and a photo. Never ask him to repeat a push because its number looks odd.

Only after his first numbers: [EYE_MEANS.pdf](EYE_MEANS.pdf) says what the numbers are good for (three rows, first that fits) and gives the one next step: 15 minutes, alone, the books still on the table (`start.py slip --hand`: push to line 2, hands off, STUCK must come). Only when that works, the second evening [SLIP_EVENING.pdf](SLIP_EVENING.pdf): a stick turns, the cart stands, the screen says STUCK. Two people, 2 hours. His factor is 30 divided by the middle number of round 1.

## It is none of these

- `Something went wrong that I did not expect (...)`: **Next:** `cat ~/smart_rover_problem.txt` and a photo of it. The last line says what broke. That is a fault of ours: tell the project's assistant, do not let him try things.
- **The power was off in the middle:** the long line of step 2 again, then GO check. It may say `... was cut off in the middle. I write it again.` or `The power was off, or something was broken off here. I begin again with git's own notes (the old ones: ...). Your files stay.` That is the repair, not a fault. A folder `GrappStar_git` or `GrappStar_yours` beside it: leave it. Work that he or a Claude saved with git commit is in `GrappStar_git`.
- `STOP: the disk is full (... MB free, I need 60). Nothing of yours is lost.` **Next:** old films onto a USB stick, then the same line again.
- `No space left on device`: **Next:** `df -h ~` and a photo. Delete nothing before somebody has looked.
- **The thin blue line at the top of the monitor:** cause unknown, we found no confirmed cure. Can he read everything? Go on. Otherwise: cable in at both ends, another cable, another monitor.
- **Same message three times:** stop for today, collect photos. Say so kindly: that is a result too.

## How this was checked

- Messages 3 to 6 and 8 to 17 of our own programs: `docs/build/test_jetson_says.py` looks for them in the programs. A changed sentence makes the test red.
- Ubuntu's sentences in 1, 18 and 19 were looked up inside the programs wget, sudo and apt of Ubuntu 24.04.
- The linked pages were found by a search, not read from beginning to end. The names of the desktop windows in 20 are from memory. **Nothing was seen on his Jetson.**
