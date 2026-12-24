"""The black parts of the dart come in three goes, the body last. Nobody may meet a file with the black body anywhere else.   python3 -m pytest -q docs/build/test_black_goes.py"""
import glob, io, os, re, sys, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, ROOT + "/kedge")
import round37 as R
W = ROOT + "/kedge/pack_v39/WAIT_for_the_five_sizes/"


def names(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        t = b"".join(z.read(n) for n in z.namelist() if n.endswith(("3dmodel.model", "model_settings.config")))
    return {x.decode() for x in re.findall(rb'(?:name|value)="([A-Za-z_0-9]+)"', t)}


def test_three_goes_hold_every_black_part_once():
    all_ = names(open(f"{ROOT}/kedge/pack_v39/{R.SOURCE}/round11_strong_black_parts_PPA-CF.3mf", "rb").read()); parts = [n for g in R.GOES for n in g[2]]
    assert len(parts) == len(set(parts)) == 16 and set(parts) <= all_
    for g in R.GOES:
        have = names(open(f"{W}{g[1]}/{g[0]}.3mf", "rb").read())
        assert set(g[2]) <= have and not (set(parts) - set(g[2])) & have, g[0]
        with zipfile.ZipFile(f"{W}{g[1]}/{g[0]}.3mf") as z: assert b"PPA-CF" in z.read("Metadata/project_settings.config")


def test_the_black_body_lies_only_in_its_own_folder():
    """print folders, the student's folder and the print zips; old rounds only in a folder whose name says do not print"""
    bad = []
    def look(data, name):
        if name.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z: [look(z.read(n), f"{name} -> {n}") for n in z.namelist() if n.endswith((".3mf", ".zip"))]
        elif "frame" in names(data) and ("PPA" in name or "black" in name): bad.append(name)
    for p in ("kedge/pack_v3[789]/**/*.3mf", "docs/**/*.3mf", "docs/**/*.zip"):
        for f in glob.glob(f"{ROOT}/{p}", recursive=True):
            if "do_not_print" not in f: look(open(f, "rb").read(), os.path.relpath(f, ROOT))
    assert bad == [f"kedge/pack_v39/WAIT_for_the_five_sizes/{R.GOES[2][1]}/{R.GOES[2][0]}.3mf"], bad


def test_the_papers_say_the_order():
    import subprocess
    for f in ("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", "kedge/pack_v39/KEDGE_round11_what_is_in_each_file.pdf", "docs/build/black_dart_evenings/BLACK_DART_EVENINGS.pdf"):
        t = " ".join(subprocess.run(["pdftotext", "-layout", f"{ROOT}/{f}", "-"], capture_output=True, text=True, check=True).stdout.split())
        assert "three goes" in t and "must be black" in t and not re.search(r"99 g|6 h 30", t), f
