"""Look at the student's five sizes BEFORE fits_from_test.py: is a number missing, impossible, swapped, or only read with a ruler?  Changes no file of the dart.
   python five_sizes.py pin=5.50 shaft=9.00 cover=26.20 tray=22.00 body=22.30 filed=0        (add the word sure when the student has measured again and it stays so; a comma, "mm" and capitals are understood; "filed" = taken off the leg's hole)
Ends with 0 = go on (prints the next command), 2 = ask the student first (prints the words), 3 = the printer is off too far for this table."""
import sys, json, os, subprocess
D = dict(pin=5.50, shaft=9.00, cover=26.20, tray=22.00, body=22.30); NAME = dict(pin="the small six-sided piece, from flat side to flat side", shaft="the thick round shaft, across the round part", cover="the top cover (the one with the long groove), across the end that stood on the bed",
    tray="the lower tray, across", body="the body, the gap between its two long walls")
def look(args):
    ask, note, m = [], [], {}; sure = "sure" in args; args = [a for a in args if a != "sure"]
    for a in args:
        k, _, v = a.partition("="); k = k.strip().lower().replace("hole_taken_off", "filed"); v = v.strip().lower().replace("mm", "").replace(",", ".").strip()
        if k not in D and k != "filed": ask.append(f'I do not know the name "{k}". The names are: {", ".join(D)}, filed.'); continue
        try: m[k] = float(v)
        except ValueError: ask.append(f"I cannot read the number for {NAME.get(k, 'what you filed off')}. Please send it again, like 5.50.")
    for k in D:
        if k not in m and not any(NAME[k] in t for t in ask): ask.append(f"One number is missing: {NAME[k]}. It should be near {D[k]:.2f} mm.")
    if "filed" not in m: ask.append("Did the small six-sided piece go into the leg by thumb, or did you have to file the hole? Filed: how wide was the hole before and after, in mm?")
    elif not 0 <= m["filed"] <= .6: ask.append(f"You wrote {m['filed']:g} mm filed off the leg's hole. That is a lot. Is that the depth, or how much wider the hole is now?")
    far = [k for k in D if k in m and abs(m[k]-D[k]) > .8]
    for a in list(far):
        for b in D:
            if a != b and b in m and a in far and abs(m[a]-D[b]) <= .5 and abs(m[b]-D[a]) <= .5: ask.append(f"Can it be that two numbers changed places? {m[a]:g} fits better to {NAME[b]}, and {m[b]:g} to {NAME[a]}."); far = [k for k in far if k not in (a, b)]
    for k in far:
        q = next((f" Did you mean {m[k]*f:.2f}?" for f in (.1, 10.) if abs(m[k]*f-D[k]) <= .8), ""); ask.append(f"{NAME[k][0].upper()+NAME[k][1:]}: you wrote {m[k]:g} mm, it should be near {D[k]:.2f}.{q} Please measure it once more and send a photo with the caliper on it.")
    if ask or sure: return ask, note, m
    if m["tray"] >= m["body"]:
        ask.append(f"By your numbers the lower tray ({m['tray']:g}) is as wide as the gap in the body ({m['body']:g}) or wider. Then it could not go in by hand. Did it go in? "+("Or did the two numbers change places?" if abs(m["tray"]-D["body"]) <= .15 and abs(m["body"]-D["tray"]) <= .15 else "Please measure both once more."))
    if sum(abs(m[k]*2-round(m[k]*2)) < 1e-6 for k in D) >= 4: ask.append("Did you read these with a ruler? A ruler is too coarse here, that is not your fault. Is there a caliper at school or with a neighbour? If not, tell me by feel. For the leg's small piece, the round shaft, the covers and the lower tray: goes in by thumb, stiff, had to file, or rattles?")
    e = {k: m[k]-D[k] for k in D}; out = sorted((e[k], k) for k in ("pin", "shaft", "cover", "tray"))
    if out[-1][0]-out[0][0] > .3: ask.append(f"Two numbers do not go together: {NAME[out[0][1]]} came out {-out[0][0]:.2f} mm too narrow, {NAME[out[-1][1]]} {out[-1][0]:.2f} mm too wide." if out[0][0] < 0 else f"{NAME[out[-1][1]][0].upper()+NAME[out[-1][1]][1:]} is {out[-1][0]:.2f} mm too wide, the others much less. Please measure it once more."); ask[-1] += " Please measure these two once more." if out[0][0] < 0 else ""
    return ask, note, m
def left(m, new):
    """what is really left on each side after the change: the new gap in the drawing minus the print error"""
    e = {k: m[k]-D[k] for k in D}; return dict(covers=new["cover_side"]-(e["cover"]-e["body"])/2, tray=new["deck1_side"]-(e["tray"]-e["body"])/2)
if __name__ == "__main__":
    ask, note, m = look(sys.argv[1:])
    if ask: print("ASK THE STUDENT FIRST. Words to send:\n"); [print(" -", t) for t in ask]; sys.exit(2)
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../round10/checks/fits_from_test.py"), "sure"]+[f"{k}={m[k]}" for k in D]+[f"hole_taken_off={m['filed']}"], capture_output=True, text=True); print(r.stdout)
    if r.returncode not in (0, 3): print(r.stderr); sys.exit(2)
    new = dict(cover_side=.15, deck1_side=.20, leg_hex=.06, run=.40); new.update({l.split()[0]: float(l.split()[1]) for l in r.stdout.splitlines() if l.split() and l.split()[0] in new}); g = left(m, new)
    print("What is really left on each side after the change (drawing minus print error; the drawing wants 0.15 and 0.20):"); [print(f"   {k:7s}{v:5.2f} mm  {'good' if v >= .10 else 'tight, it will need filing' if v >= .03 else 'IT WILL NOT GO IN'}") for k, v in g.items()]
    if min(g.values()) < .03: print("\nSTOP. The table cannot take up this much. Do not start the chain. Words to send:\n - Your printer makes this plastic too wide for our parts. Please print the small fit test (1_dart_fit_test_PLA) and tell me what slides. We look at the printer first (flow, first layer)."); sys.exit(3)
    new = {k: v for k, v in new.items() if v != dict(cover_side=.15, deck1_side=.20, leg_hex=.06, run=.40)[k]}; print("\nGO ON, copy both lines, then WHEN_THE_FIVE_SIZES_COME.md, step 2:\n  export KOV_FIT='%s'\n  export FIVE_SIZES='%s'" % (json.dumps(new), " ".join(f"{k}={m[k]}" for k in (*D, "filed"))))
