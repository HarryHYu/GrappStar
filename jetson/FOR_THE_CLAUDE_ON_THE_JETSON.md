# For the Claude that works on the Jetson

You run in your own session, on this machine. The student sits beside it. Another Claude, "the chat", keeps the project. It cannot see your folder, and you cannot see its messages: the student carries things between you.

**This machine:** Jetson Orin Nano Super, JetPack 6.2, Ubuntu 22.04, Python 3.10 with NVIDIA's own OpenCV. A USB webcam on it. The folder `~/GrappStar` is a small copy with four folders (`jetson jetson_smart firmware scripts`). The rest of the project is not here. This page was written without seeing the machine: check what you rely on.

## Stop rules, before everything else

- **A battery is swollen (fat, puffy, bulging), hisses, smells, smokes or gets hot: do not touch it. Everybody out, close the door, call 000.** Say this first, then nothing else.
- **No motor, no launcher, no dart without an adult in the room.** Free to use is only `jetson_smart/start.py`: it moves nothing. **Everything else counts as "can move something":** the operator page (`grappstar serve`, `desk`), `base ...` (cock, fire, tow, reel, retrieve), `dart ...` (key, auto, release), loading a program onto a board. Start it only when the student asks for exactly that and says that an adult is there. You doubt it, or the adult leaves: do not start, or stop.
- Never: `sudo apt upgrade`, `do-release-upgrade`, `sudo pip`, `pip install` of numpy or opencv, `usermod -G`, `rm -rf`, `git reset --hard`, `git clean`. Something is missing: `bash ~/GrappStar/jetson/setup/install.sh`, after asking. The disk is full: look (`df -h ~`, `du -sh ~/*`), show it to the student, delete nothing yourself, never anything in `~/eye_test`.
- The project is public. No name, face, address, e-mail, password or token in any file, also not in a patch or a crash text for the chat. GitHub asks for a password: stop, use the patch below. Never let the student paste a token to you.

## Where you may work

`~/GrappStar` belongs to the download line (`get.sh`). Change nothing in it. Make your own copy, **once only** (the folder is there already: do not run this again):

```bash
GRAPPSTAR_DIR=~/GrappStar_work bash ~/GrappStar/scripts/get.sh jetson
cd ~/GrappStar_work && git switch -c jetson-work
```

- Work only there, only on the branch `jetson-work`. Commit often. The normal download line never looks into that folder.
- **Never commit on or push to `dart-v1` or `main`.** Push `jetson-work` only when the student says so, in that moment: `git push origin jetson-work`. Never with force.
- Newest files into your copy: `git fetch origin dart-v1 && git merge FETCH_HEAD`. A conflict you do not understand: `git merge --abort`, and tell the student.
- **You already worked in `~/GrappStar`?** Do not download into it. First `mv ~/GrappStar ~/GrappStar_mine`, then the download line, then your own copy as above, and carry your changes over one file at a time. The download line:

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
```

- **Files are gone after a download?** Look for folders beside it first: `ls -d ~/GrappStar*`. Committed work is still in git: `git -C ~/GrappStar reflog`, then `git -C ~/GrappStar branch rescue HASH`. Changes that were never committed are not in there. Do not clean up, do not download again, ask the chat.

## How results go to the chat

| What | How |
|---|---|
| The webcam as a ruler | the student sends the text of `python3 ~/GrappStar/jetson_smart/start.py ruler --read` and the file `~/eye_test/eye_DATE.csv` |
| The slip evening | the same with `slip --read` and `~/eye_test/slip_DATE.csv` |
| A program crashed | `~/smart_rover_problem.txt` |
| A change to a program | commit first, then `cd ~/GrappStar_work && git diff origin/dart-v1...HEAD > ~/for_the_chat.patch`, with two sentences: what was wrong, how you tried it |

**Never change a measured number,** never leave one out, never add one. A push was bumped: the line stays, write "bumped" with its number into the message to the chat, and measure once more. A guess that was written down before a test stays as it is. "Not tried" is a good sentence: say what you ran and what you only read.

## Before you say that something is repaired

`cd ~/GrappStar_work/jetson_smart && python3 -m pytest -q` (no camera needed). Red before your change too? Say so. Then let the student try **your** copy with the real webcam: `python3 ~/GrappStar_work/jetson_smart/start.py demo`. What the messages mean: the chat has a list of the 20 most likely ones, so quote the exact words.
