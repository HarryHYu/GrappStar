"""LOGBOOK_FACTS.html: one page for each test with the facts from the forms, for the day's page in the logbook.
after_a_test.py calls it after every test. It never writes what somebody thought, felt or learned, no advice, no "I" and no "we": a judge wants the student's own words, and the boxes for them stay empty."""
import csv, html, os, re

MARK = "FACTS FROM THE FORMS. A program put this page together, the student did not write it. Now write in your own words what you thought."
OWN = ("What surprised you?", "Was your guess right or wrong, and why?", "What do you change now, and why?", "Who helped, and with what? (no names)")
DONE = dict(
    drill="One printed drill of the plastic dart was pressed against the ground by hand and turned by hand, up to 40 turns for each try. Depth in mm along the drill.",
    garden="Three printed pieces, 8 cm deep, were pulled level out of the ground by hand with a luggage scale. Highest kg in the first 5 cm.",
    sand1="A cart was dug into dry sand up to its axles and pulled out level by hand with a luggage scale. Kg: highest / at the end. Turned wheels: highest on the scale, without the helper's push.",
    sand2="A printed scoop and the cart with locked wheels were pulled through dry sand by hand with a luggage scale. Scoop: highest kg between 60 and 120 cm. Cart: highest / at the end.",
    drops="A small printed scoop was put into salt or sand on a table and loaded with 50 g. Y = it held, it moved less than 1 cm.")
NOT = dict(
    drill="Not tried here: the dart itself, its motors, a drill that goes in all the way under load.",
    garden="Not tried here: other ground, another depth, the dart.",
    sand1="Not tried here: wheels turned by motors, more than the first 4 cm with turned wheels, any anchor.",
    sand2="Not tried here: a thrown scoop, damp or firm sand, a real rover.",
    drops="Not tried here: the big scoop, and how many kilos a scoop holds.")
e = lambda x: html.escape(str(x), quote=False)

def rows(f):
    """(lines above the table, rows) of a kept table"""
    if not os.path.exists(f): return [], []
    L = open(f, encoding="utf-8").read().splitlines(); return [l[1:].strip() for l in L if l.startswith("#")], list(csv.DictReader(l for l in L if l.strip() and not l.startswith("#")))
def grid(head, body): return "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in body) + "</table>"
def pulls(R, two):
    """every pull, also the spoiled ones: one line for each round, one column for each piece"""
    P = list(dict.fromkeys(r["piece"] for r in R)); soils = {r["soil"] for r in R}; where = {r["round"]: r["soil"] for r in R}; N = list(dict.fromkeys(r["round"] for r in R)); notes = []
    def cell(n, p):
        o = []
        for r in R:
            if (r["round"], r["piece"]) != (n, p): continue
            a, b = r["kg_first_5cm"].strip(), r["kg_60_to_120cm"].strip(); x = " / ".join(v for v in ((a, b) if two and p != "one scoop" else (b or a,) if two else (a or b,)) if v) or "empty"; end = r["end"].strip()
            note = re.sub(r"^no\. \d+\s*[;,]?\s*$", "", (r["note"] or "").strip())                 # the number of the slip alone is nothing odd
            if note: notes.append(f"Round {n}, {p}: \"{note}\"")
            o.append(x + (f" ({end})" if end not in ("", "out") else ""))
        return "; ".join(o) or "not pulled"
    return grid(["Round"] + P, [[n + (f", {where[n]}" if len(soils) > 1 else "")] + [cell(n, p) for p in P] for n in N]), notes
def tries(A):
    K = list(dict.fromkeys((r["ground"], r["push_g"], r["lean_deg"], r.get("way") or "right", r.get("part") or "first") for r in A)); n = max((sum((r["ground"], r["push_g"], r["lean_deg"], r.get("way") or "right", r.get("part") or "first") == k for r in A) for k in K), default=0); body = []
    for k in K:
        v = [r for r in A if (r["ground"], r["push_g"], r["lean_deg"], r.get("way") or "right", r.get("part") or "first") == k]
        body.append([f"{'dug bed' if k[0] == 'bed' else k[0] + ' ground'}, {float(k[1]):g} g, {float(k[2]):g} degrees" + (", turned the wrong way" if k[3] == "wrong" else "") + (", second visit" if k[4] == "repeat" else "")] + [f"{max(r.get(m) or 0 for m in ('mm10', 'mm20', 'mm40')):g}" + (" still going" if r.get("going") == "yes" else "") for r in v] + [""] * (n - len(v)))
    return grid(["Ground, push, lean"] + [f"Try {i + 1}, mm" for i in range(n)], body)
def page(P, q, guesses, own=""):
    k = q.get("job", q["key"]); head, body, notes = [], "", []
    if k == "drill":
        body = tries(q.get("tries", [])); f = os.path.join(P.raw, "drill.csv"); head = rows(f)[0]; said_ = {}
        for r in rows(f)[1]:
            if (r.get("note") or "").strip(): said_.setdefault(r["note"].strip(), []).append(r)
        notes = [f"{len(v)} {'try' if len(v) == 1 else 'tries'}{' in loose soil' if all(r['ground'] == 'bed' for r in v) else ''}: \"{n}\"" for n, v in said_.items()]
    elif k in ("garden", "sand1", "sand2"):
        head, R = rows(P.garden if k == "garden" else P.sand); scoop = {r["round"] for r in R if r["piece"] == "one scoop"}; mine = {"sand1": lambda r: r["round"] not in scoop, "sand2": lambda r: r["round"] in scoop}.get(k, lambda r: True); body, notes = pulls([r for r in R if mine(r) and (r["kg_first_5cm"] + r["kg_60_to_120cm"] + r["end"]).strip()], k != "garden")
    elif k == "onehour":
        _, R = rows(os.path.join(P.raw, "onehour.csv")); R = [r for r in R if (r["hour_kg"] + r["end"]).strip()]; body = grid(["Pull", "kg", "How it ended"], [[r["hour_pull"], r["hour_kg"] or "empty", r["end"] or "out"] for r in R])
    elif k == "drops":
        _, R = rows(os.path.join(P.raw, "bites.csv")); body = grid(["Try"] + [str(i + 1) for i in range(len(R))], [[n] + [(r.get(c) or "").strip() for r in R] for c, n in (("dropped", "dropped"), ("set_by_hand", "laid down by hand"), ("by_hand_coins", "by hand, with coins")) if any((r.get(c) or "").strip() for r in R)]); notes = [f"Try {i + 1}: \"{r['note'].strip()}\"" for i, r in enumerate(R) if (r.get("note") or "").strip()]
    said = [h for h in head if re.match(r"(loose soil, bed or bucket, and its day: *\S|dents, way of turning and point looked at[^:]*: *\S|only pressed, not turned, mm of the first 5: *\S|scale checked|the scale showed|cart and load kg: *\S|wheels cm high and wide: *\S|dry and loose down to cm: *\S|every cut ran flat: *\S|helper_push_kg= *\S|the helper's push was|no more rounds|ended: *\S|note: *\S)", h)]; said = [re.sub(r"^helper_push_kg= *(.*)", r"helper's push: \1 kg", x) for x in said]
    wrong = notes + [f"Not counted: {x}" for x in q.get("bad", [])] + [re.split(r"\. (?:Look at|Did|Ask)", x)[0][0].upper() + re.split(r"\. (?:Look at|Did|Ask)", x)[0][1:] + "." for x in q.get("odd", ())]
    out = q["out"].replace("our guess", "the guess") + (" Damp sand is another ground." if q.get("damp") else "")
    if q["key"] in ("garden", "sand1", "sand2") and q.get("words") and not q.get("damp"): out = q["words"] + " " + q["out"]
    why = q.get("why_not") or []; open_ = (["Nobody goes on in this ground: ended early, no answer." if (q.get("words") or "").startswith("Ended") else "Not finished: some boxes or rounds are still empty."] if q["open"] and not why else []) + [x[0].upper() + x[1:].split(", practise")[0] + "." for x in why] + ([NOT[k]] if k in NOT else [])
    ul = lambda L: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in L) + "</ul>"
    return f"<section><p class=m>{MARK}</p><h1>{e(q['title'].rstrip('?'))}, {e(q['day'])}</h1><p>Place (no address): ________________________ From ______ to ______ &nbsp; Films in the folder: ________________</p><h2>What was done</h2><p>{e(DONE.get(k, 'The numbers of this test: ' + q['n'] + '.'))}</p>" + (ul(said) if said else "") + ("<h2>Every number</h2>" + body if body else "") + f"<h2>Counted</h2><p>{e(out)}</p>" + (f"<h2>Guessed before the test, by sums of an AI tool</h2>" + (f"<p>{e(own)}</p>" if own else "") + (grid([c.strip() for c in guesses[1].strip("|").split("|")], [[c.strip() for c in l.strip("|").split("|")] for l in guesses[3:]]) if guesses else "") if guesses or own else "") + "<h2>What went wrong or looked odd</h2>" + (ul(wrong) if wrong else "<p>Nothing is written on the form.</p>") + "<h2>Still open</h2>" + ul(open_ or ["Nothing on this page says it."]) + "<h2>Your own words, by hand</h2>" + "".join(f"<p class=b>{x}</p>" for x in OWN) + "</section>"
def write(P, L, guessed):
    """L: the tests as after_a_test.py knows them, the newest last"""
    S = "body{font:15px/1.35 Arial,sans-serif;max-width:46em;margin:1em auto;padding:0 1em;color:#111}h1{font-size:21px;margin:.4em 0 .2em}h2{font-size:15px;margin:.8em 0 .1em}p{margin:.2em 0}ul{margin:.1em 0;padding-left:1.2em}table{border-collapse:collapse;margin:.3em 0}td,th{border:1px solid #888;padding:.1em .45em;text-align:left}.m{border:2px solid #111;padding:.3em .5em;font-weight:bold}.b{border:1px solid #111;height:4.2em;padding:.2em .4em;margin:.3em 0}section+section{margin-top:3em}@page{size:A4;margin:10mm 13mm}@media print{body{font-size:10px;line-height:1.22;margin:0;max-width:none;padding:0}h1{font-size:16px}h2{font-size:11px}section+section{break-before:page;margin:0}.b{height:6em}}"
    open(os.path.join(P.out, "LOGBOOK_FACTS.html"), "w", encoding="utf-8").write(f"<!DOCTYPE html><meta charset=utf-8><meta name=viewport content=\"width=device-width\"><title>Facts for the logbook</title><style>{S}</style>" + "".join(page(P, q, guessed(P, q), q.get("own", "")) for q in L))
