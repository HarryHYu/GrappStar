# The clean copy: one page for you

**What it is.** A folder with only what a judge needs: about 1,200 files, 200 MB, instead of 5.7 GB. No history, no notes, no names. It is made new each time by a program. **Nothing goes online by itself. You decide if, when and to whom.**

## On the day you want it

1. **Write your private words first.** Make the file `~/.config/grappstar/private_words` with one word per line: your full name, friends, teachers, school, street, nicknames. It stays on your computer. The program only knows the names in the project's history, so without this file it cannot find the others.
2. In the project folder, in Terminal:
   ```
   python3 -m pip install pypdf pillow
   python3 scripts/clean_copy/make_clean_copy.py ~/clean_copy
   ```
   It also needs `pdftotext` (on a Mac: `brew install poppler`).
3. **The last line must say `CLEAN: nothing found.`** "STOP: files are new" means: look at the files it names, then run it again with `--accept` at the end and a new folder name. "NOT CLEAN" means: show it to nobody, send me the list.
4. **Open the folder and look yourself**, ten minutes: `README.md`, `site/index.html`, five pictures, two PDFs. A program does not see a face, a number plate or a school shirt in a picture.
5. Ask an adult and read the rules of the competition.

## How to hand it over

| Way | Clicks | Who sees it |
|---|---|---|
| **A. A zip (my choice)** | right click on the folder, Compress. Send it, or share it from your cloud drive with only the people who need it | only they. Your GitHub name is not in it |
| **B. A new project on GitHub** | GitHub, **+**, **New repository**, a new name, **private**, no README, **Create repository**. Then the lines below. Later, only if you want: Settings, Danger Zone, Change visibility | you, until you invite somebody or make it public. **Your account name is in the address** |

```
cd ~/clean_copy
git init -b main
git config user.name "the team"
git config user.email "YOUR-NOREPLY-ADDRESS"
git add -A && git commit -m "Clean copy"
git remote add origin THE-ADDRESS-GITHUB-SHOWS
git push -u origin main
```
The noreply address stands on GitHub under Settings, Emails. The browser cannot do this step: it takes at most 100 files at a time. Nobody has tried way B with this copy yet.

**Never** make the old project public for judges instead, and never copy its hidden `.git` folder into this one. Keep the old project: its dates are your proof of who did what, and when.

## Good to know

- Your state stands in the safety papers (its law is named there). Your name does not.
- There is no licence yet. People may look, not copy.
- The plates in the copy are the state of that day. Some launcher plates are being drawn again.
- A judge may ask about the AI tool. The README says it openly.
