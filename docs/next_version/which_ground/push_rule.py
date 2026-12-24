"""The helper's push on the sand morning, looked up from the dry run. The ONLY place of the rule: page 3 of SAND_DAY and page 11 of the thin folder print this table.
D = kg to drag the cart with locked wheels on a smooth floor. S = kg behind the cart while the helper turns the wheels and they slip.
own  = 4 x (S - D) / D. The 4 is calculated and may be 1.5 to 5.5. Over 1.3: the helper pushes the cart, practise again.
push = half way between own and 0.7, our GUESS for every helper. This number goes on the form, as helper_push_kg.
The halving is already IN the table. No program and no person halves it again. Why half way: push_needed.py, turned_decides.py (calculated from guesses, nobody has pulled).
python push_rule.py prints the table and tests itself."""
from fractions import Fraction as F
GUESS, LIMIT = F("0.7"), F("1.3"); DS = ("1.0", "1.2", "1.4", "1.5", "1.6", "1.8", "2.0", "2.4"); XS = ("0", "0.1", "0.2", "0.3", "0.4", "0.5")          # D on top, S minus D on the left
def own(x, d): return 4 * F(str(x)) / F(str(d))
def push(x, d):
    """the number for the form, as text with one decimal, a five goes up"""
    n = int((own(x, d) + GUESS) / 2 * 10 + F(1, 2)); return f"{n // 10}.{n % 10}"
def practise(x, d): return own(x, d) > LIMIT
def box(x, d): return "again" if practise(x, d) else push(x, d)          # what the papers print: no number where the helper pushes the cart
if __name__ == "__main__":
    assert push("0.3", "1.5") == "0.8" and own("0.3", "1.5") == F("0.8") and push(0, "1.0") == "0.4" and practise("0.4", "1.2") and not practise("0.3", "1.0")
    print("S - D  " + "".join(f"{d:>7s}" for d in DS)); [print(f"{x:5s}  " + "".join(f"{push(x, d) + ('*' if practise(x, d) else ' '):>7s}" for d in DS)) for x in XS]; print("* = practise again")
