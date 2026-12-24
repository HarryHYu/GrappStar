"""The printed order of the garden rounds, the one place where it stands. T thick stick, L long screw, M middle stick.
Chosen, not thrown: each of the six orders once a morning, and in rounds 1 to 3 as in 4 to 6 every piece is once first, once second, once third.
Why no die: two fresh readers who played the page ran for the die, wrote its number where nobody could read it later, and filled the wrong boxes. A round done again keeps its order."""
ORDER = {1: "TLM", 2: "LMT", 3: "MTL", 4: "TML", 5: "LTM", 6: "MLT"}; ORDER.update({k + 6: ORDER[k] for k in range(1, 7)}); ORDER.update({40 + k: ORDER[(k - 1) % 6 + 1] for k in range(1, 9)})
NAME = dict(T="thick", L="long", M="middle")
def film(rnd, piece, note=""):
    """" (its film: slip 5)": the number that is said aloud and lies in the picture. Rounds 1 to 12 as printed on the form, page 8. A round done again has its slip only in the note, when somebody wrote it there; else nothing is said"""
    import re
    m = re.search(r"\bslip\s*(?:no\.?\s*)?(\d{1,2})\b", note or "", re.I); k = next((c for c, n in NAME.items() if str(piece).lower().startswith(n)), None)
    n = int(m[1]) if m else 3 * (rnd - 1) + ORDER[rnd].index(k) + 1 if k and 1 <= rnd <= 12 else None; return f" (its film: slip {n})" if n else ""
SAY = "; ".join(f"{k} and {k + 6} = " + ", ".join(NAME[c] for c in ORDER[k]) for k in range(1, 7))
