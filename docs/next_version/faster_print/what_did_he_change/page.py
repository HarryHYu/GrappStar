"""SLICER_SAYS.md, from said.json (made by slice.py with the real program).   python page.py
What did he change?   python page.py 01a 2:05 96        the program's time and grams: which change fits, which does not
python page.py words FILE      are the quoted words still in the program? FILE: the file bambu-studio"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); SAID = json.load(open(H + "/said.json"))["said"]
WHAT = {"nothing": "nothing, the file as it is", "basic": "roll: Bambu PLA Basic", "matte": "roll: Bambu PLA Matte", "support": "supports switched on", "basic+support": "PLA Basic and supports",
        "draft, settings kept": "\"0.24mm Standard\" chosen, our settings kept", "draft": "\"0.24mm Standard\" chosen, our settings thrown away", "draft+basic": "the same, and PLA Basic",
        "shapes": "opened with \"Import geometry only\"", "shapes+basic": "the same, and PLA Basic", "shapes+matte": "the same, and PLA Matte"}
FINE = {"nothing": "print", "basic": "print, if the label says so", "matte": "print, if the label says so. Our strength sums do not know Matte", "support": "supports off again, then print", "basic+support": "supports off again, then print",
        "draft, settings kept": "open the file again"}          # all others: nearly hollow
STOP = "**do not print: nearly hollow, 15 % inside.** Close without saving, open as project"
hm = lambda m: f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} min"
def fits(file, minutes, grams):
    """the changes whose time is within 2 minutes or 2 percent and whose grams are within 1.5 percent or 0.3 g: the program rounds, and a newer one may count a little differently"""
    return [r["did"] for r in SAID if r["file"].startswith(file) and abs(r["min"] - minutes) <= max(2, .02 * r["min"]) and abs(r["g"] - grams) <= max(.3, .015 * r["g"])]
# (what appears, the program's own words, what to press, does it come?)
ASKS = [
 ("On opening", [
  ("The program is older than the file", "Importing a newer 3mf file may cause compatibility issues.", "Better: update Bambu Studio first. Our files are from version 02.09.02.65", "only with an older program"),
  ("Another project is still open", "The current project has unsaved changes, save it before continue?", "Do not save, if nothing in it is yours", "only if something was open and changed"),
  ("Settings were changed before", "You can keep the modified presets to the new project or discard them", "Discard", "only if somebody changed settings before"),
  ("What to do with the file", "Open as project", "**Open as project,** OK. Never \"Import geometry only\"", "yes, when the file is dragged in. Not if somebody once ticked \"remember\""),
  ("Another printer is connected", "The printer model and settings in this 3MF file don't match the connected printer.", "It should not come: file and printer are both X2D. It comes: No, and a photo into the chat", "no"),
  ("Nozzle and filament box are not read yet", "The nozzle type and AMS quantity information has not been synced from the connected printer.", "No. The file knows the nozzle: two times 0.4 mm, standard. (Another nozzle is in the printer? Then say so in the chat)", "perhaps, once the printer is connected")]),
 ("On the left, before slicing", [
  ("Nothing asks here", "Sync filaments with AMS", "Do not press it. Look only: printer X2D 0.4 nozzle, plate \"Textured PEI Plate\", one filament. Only the roll may be changed, to what the label says", "it is a button"),
  ("Another preset was touched", "contains the following unsaved changes:", "You came off the way: close without saving, open the file again", "only if the preset is changed")]),
 ("After \"Slice plate\"", [
  ("A warning below the picture", "There are warnings after slicing models:", "Our three files give none. One comes: something was changed. Photo", "no: sliced here, no warning")]),
 ("After \"Print plate\", the last window", [
  ("Which printer", "Send print job", "Choose your X2D", "yes"),
  ("Which roll", "Not all filaments used in slicing are mapped to the printer.", "Click the coloured box and choose the place where the PLA really is, the box (AMS) or the holder outside. It must feed the left nozzle, the main one", "perhaps"),
  ("The roll is written down as another plastic", "The filament type setting of external spool is different from the filament in the slicing file.", "Is PLA really on it? Then set PLA for this place on the page \"Device\". Something else is on it: change the roll", "perhaps"),
  ("The roll may be too small", "may be insufficient for this print. Please refill or replace it.", "Weigh the roll, see the first page of the zip", "perhaps, only with the maker's own rolls in the box"),
  ("Film of the print", "Storage needs to be inserted to record timelapse.", "Switch Timelapse off", "perhaps, only if it is on"),
  ("Bed, flow and nozzle check", "Auto Bed Leveling", "Leave the switches as they are", "they are switches, no question"),
  ("The nozzle is another one", "The nozzle type doesn't match. Please re-slice.", "Stop. Photo into the chat", "should not come")])]
def table():
    o = []
    F = list(dict.fromkeys(r["file"] for r in SAID)); o += ["| He did | " + " | ".join(f.split("_")[0] for f in F) + " | Then |", "|---|" + "---|" * (len(F) + 1)]
    for k in WHAT: o.append(f"| {WHAT[k]} | " + " | ".join(next(f"{hm(r['min'])}, {r['g']:.0f} g" for r in SAID if r["file"] == f and r["did"] == k) for f in F) + f" | {FINE.get(k, STOP)} |")
    return o
def paper():
    o = ["# What Bambu Studio asks and what it says", "", "Made by `page.py`, change nothing here by hand. 24 December 2026, Bambu Studio 02.09.02.65, X2D with 0.4 mm nozzle, files 01a, 02 and 03 of the first week.", "",
         "**How we know it.** Time and grams: the real program sliced every variant (CALCULATED by it, nothing printed). The questions: the words are the program's own, read out of the program. **We did not see its window:** at the first start it wants its owner to accept terms, and that is not ours to do. So which question comes, and in which order, is judged from these words and from what stands in our files (GUESSED). Without a real printer nobody here can see the last window, the filament box, the messages on the printer's own screen, or the order on a Mac.", "",
         "## What did he change? Read it from time and grams", "", *table(), "",
         "- **01a says about 40 g, or 02 about 11 g: the settings of the file are gone.** That is the one that matters: the pieces would be nearly hollow and much weaker, and our stop kilos would not be true for them.",
         "- **Less time, the same grams or a little more:** another roll was chosen. Matte weighs more than Basic: that tells them apart.",
         "- **Supports can not be read from the numbers of 01a and 03:** they need none, so the program adds none. With 02 it is 2 minutes more.",
         "- **The white card weighs the same with every change:** it is so thin that it has no inside. Its numbers tell only the roll. Nothing is lost: it only has to be flat.",
         "- **Not in the table: the speed chosen on the printer's own screen.** It changes the real time, not what the program says. The wrong nozzle can not be read from the numbers either, as far as we could try.",
         "- **No line fits?** Do not guess. Ask for a photo of the whole window, left side too. `python page.py 01a 2:05 96` says which lines fit.", "",
         "The X2D has no preset called draft. The coarsest one is \"0.24mm Standard\". Our files 01a and 02 are coarser already (0.28 mm).", "", "## What it asks, in the order we expect", ""]
    for t, L in ASKS: o += [f"**{t}**", "", "| What it is about | Its own words | Press | Does it come? |", "|---|---|---|---|"] + [f"| {a} | \"{b}\" | {c} | {d} |" for a, b, c, d in L] + [""]
    o += ["**Anything else, or two of them at once: press nothing, photo into the chat.**", ""]
    return "\n".join(o)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["words"]:
        t = open(a[1], "rb").read(); bad = [b for _, L in ASKS for _, b, _, _ in L if b.encode() not in t]; print("not in the program:", bad); sys.exit(bool(bad))
    if a:
        h, _, m = a[1].replace("h", ":").replace(" ", "").partition(":"); mi = int(h) * 60 + int(m or 0); L = fits(a[0], mi, float(a[2])); print("\n".join(f"{WHAT[k]}: {FINE.get(k, STOP)}" for k in L) or "no change we know gives these numbers: ask for a photo of the whole window"); sys.exit()
    open(H + "/SLICER_SAYS.md", "w", encoding="utf-8").write(paper()); print("written SLICER_SAYS.md")
