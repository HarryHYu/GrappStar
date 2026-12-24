"""WHEN_THE_JETSON_SAYS_SOMETHING.md quotes our programs: do they still say it?"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = "jetson_smart/smart_rover/"
SAID = {"scripts/get.sh": ["this folder is on another branch, an old one or your own.", "a file was changed here, and the newest files touch it too.", "Nothing was changed. Type: mv ", "   Then the same line again. Your own files are then in the folder ", "somebody saved own work in this folder (git commit), and there are newer files too.", " has the name of a new file of the project.", "An older try was not finished. It now lies in ",
                           "Nothing in it was changed. Do not delete it: your own files are in there.", "files here were not the project's own. Copies of them are now in ", " was cut off in the middle. I write it again.",
                           "The power was off, or something was broken off here. I begin again with git's own notes (the old ones: ", "). Your files stay.", "STOP: ", "the disk is full (", " MB free, I need 60). Nothing of yours is lost."],
        P + "__main__.py": ["The part OpenCV is missing or broken. On the Jetson, with internet, type: bash ~/GrappStar/jetson/setup/install.sh   Then start me again.", "The part numpy is too new for this OpenCV (", "Type: python3 -m pip uninstall -y numpy   Then start me again.",
                            "This is not the Jetson's own Python. Type ", " in place of python3, the rest stays.", "Something went wrong that I did not expect (", "smart_rover_problem.txt"],
        P + "demo.py": ["I see no camera on the USB plugs.", "Pull the webcam's USB plug and put it in again.", "but none gives a picture.", "Close other camera programs,", "then USB plug out and in again.", "The GrappStar window still has camera ", 'pkill -f "grappstar serve"',
                        "Ubuntu does not let you use the camera yet.", "sudo adduser $USER video", "I find no monitor. Sit at the Jetson's own screen, open a terminal there and type the same line (over ssh it can't work).",
                        "too dark, or no pattern: switch a light on", "I see too little ground: tilt the camera down", "the picture never changes: USB plug out and in again", "NOT ALLOWED", "CAMERA BUSY", "NO PICTURE", "CANNOT TELL"]}


def test_quotes_stand_in_the_programs():
    page = (ROOT / "docs/build/WHEN_THE_JETSON_SAYS_SOMETHING.md").read_text(encoding="utf-8")
    for f, q in SAID.items():
        t = (ROOT / f).read_text(encoding="utf-8").replace('"\n                "', "")
        for s in q:
            assert s in page, ("page", s)
            assert s in t, (f, s)


def test_no_next_line_deletes():
    page = (ROOT / "docs/build/WHEN_THE_JETSON_SAYS_SOMETHING.md").read_text(encoding="utf-8")
    rest = page.split("## The 20 messages")[1]
    for bad in ("`rm ", "sudo rm", "apt upgrade", "apt full-upgrade", "sudo pip", "usermod", "reset --hard", "git clean", "`kill"):
        assert bad not in rest, bad
    assert [n for n in range(1, 21) if f"\n**{n}.**" not in rest] == [] and "\u2014" not in page
