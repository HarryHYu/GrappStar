"""Do the pictures still carry their honest line?      python3 -m pytest -q docs/media/src/test_pictures_honest.py
PICTURES_AGAINST_NUMBERS.md says why. If a sum changes, change the numbers here and beside the pictures together."""
import os, re
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
read = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()
SELDOM = r"6 to 21 of 100"


@pytest.mark.parametrize("f,words", [
    ("docs/media/README.md", ["The good case, and an older dart", SELDOM, r"8\.1 m/s"]), ("README.md", ["seldom get so far", "The drill film shows the good case"]),
    ("site/films.html", ["show the good case", SELDOM, "version 37"]), ("site/dart.html", ["The good case, about twice", "the one in the pictures"]), ("site/proof.html", ["The good case"]),
    ("site/index.html", ["Computer animation of the good case", "only about 6 to 21 of 100"]), ("site/mission.html", ["The good case, both drills", "as in this picture: only about 6 to 21 of 100", "All the way in: rare", r'data-ground="settled"']), ("base/out/system/sim.html", ["calculated, never tried", r'"range_m":4\.6', "0 to about 16 of 100 places"]),
    ("base/tools/web/system_app.js", ["calculated, never tried", "0 to about 16 of 100 places"]), ("base/out/explainer/chain.html", ["should fly about 4\\.8 m, calculated"]), ("base/out/explainer/reel.html", ["9 m of line in"]), ("kedge/sim_righting/index.html", ["An older study"]), ("docs/report/GrappStar_Report.md", ["by our sums they seldom get so far"])])
def test_the_line_is_there(f, words):
    t = re.sub(r"\s+", " ", read(f))
    for w in words: assert re.search(w, t), (f, w)


def test_every_picture_and_film_is_in_the_readme():
    t = read("docs/media/README.md"); names = [n for d in ("", "film") if os.path.isdir(os.path.join(ROOT, "docs/media", d)) for n in os.listdir(os.path.join(ROOT, "docs/media", d)) if n.endswith((".mp4", ".webp", ".png") + ((".jpg",) if not d else ()))]
    assert not [n for n in names if n not in t]
    assert not [q for q in re.findall(r"^\*\*(\w+): what is calculated", t, re.M) if len(re.findall(rf"^\*\*{q}: what is calculated", t, re.M)) > 1], "told twice"
