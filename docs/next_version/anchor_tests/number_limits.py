"""The limits of the numbers a student writes down: limits.json, read by every program that takes them.   python number_limits.py -> docs/build/NUMBERS_YOU_WRITE.md
number(text)      the number, or None. Only digits with one point or comma: 1e1, nan and 5 kg are no numbers
why(key, text)    "" when the number is possible, else what is wrong, with the right unit where it can be seen"""
import json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(H, "limits.json"), encoding="utf-8")); L, LATER = J["numbers"], J["later"]; EVERY = {**L, **LATER}; OUT = os.path.join(H, "../../build/NUMBERS_YOU_WRITE.md")


def number(t, signed=False): t = str(t).strip().replace(",", "."); return float(t) if re.fullmatch((r"[+-]?" if signed else r"\+?") + r"(\d*\.?\d+|\d+\.)", t) else None
def why(key, t):
    c = EVERY[key]; v = number(t, c.get("signed"))
    if v is None: return f"'{t}' is not a number"
    if c.get("whole") and not str(t).strip().isdigit(): return "the round must be a whole number"
    if 0 < v < c.get("gap", 0): return f"{t} {c['unit']} cannot be, " + {"g": f"{v:g} kg are {v * 1000:g} g", "mA": f"{v:g} A are {v * 1000:g} mA"}.get(c["unit"], f"{v:g} cm are {v * 10:g} mm")
    if not c["min"] <= v <= c["max"]: return f"{c['unit'] or 'the round'} must be between {c['min']:g} and {c['max']:g}"
    return ""


def page():
    o = ["# The numbers you write down", "", "Made by `docs/next_version/anchor_tests/number_limits.py` out of `limits.json`. **Change nothing here by hand.** Paper, both phone pages and the programs on the laptop take and refuse the same numbers; `tests/test_limits.py` throws the same values at all of them. Nothing has been measured yet.", "",
         "## Until 4 January", "", "**Write what the scale shows, also when it looks strange.** On paper: write the unit if it is not the printed one. A number that cannot be is asked back, nobody repairs it.", "", "| What | Where | Unit | How it is read | Possible | The phone asks again | Cannot be |", "|---|---|---|---|---|---|---|"]
    o += [f"| {c['what']} | {c['where']} | {c['unit']} | {c['read']} | {c['min']:g} to {c['max']:g} | {c.get('ask', '')} | {c['wrong']} |" for c in L.values()]
    row = lambda c: f"| {c['what']} | {c['where']} | {c['program']} | {c['unit']} | {c['read']} | {c['min']:g} to {c['max']:g} | {c.get('ask', '')} | {c['wrong']} |"
    later = ["## After 4 January", "", "| What | Where | Which program reads it | Unit | How it is read | Possible | The phone asks again | Cannot be |", "|---|---|---|---|---|---|---|---|"] + [row(c) for c in LATER.values()] + ["", "**What the programs do with a slip of the pen,** in both tables:", "", "| Written | What happens |", "|---|---|"] + [f"| {a} | {b} |" for a, b in J["does"]] + ["", "### Written down, but no program reads it", "", "| What | Where | Usual | |", "|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in J["later_paper_only"]] + ["", "The launcher's own program is not in this table: it has its own limits.", ""]
    return "\n".join(o + ["", "## Numbers that no program reads", "", "| What | Where | Usual | |", "|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in J["paper_only"]] + ["", "**Rounds.** Twelve lines are not twelve rounds. A round counts when nothing in it broke or hit a stone. 12 rounds of which two are void are 10: \"10 of 12 rounds, go on\". Do the void ones again, with new numbers.", ""] + later)


if __name__ == "__main__": open(OUT, "w", encoding="utf-8").write(page()); print("NUMBERS_YOU_WRITE.md", len(L), "numbers and", len(LATER), "later")
