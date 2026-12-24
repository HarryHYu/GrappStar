"""TAKE_THE_SUPPORTS_OFF.pdf belongs to the print files it was drawn from. Red: run docs/next_version/faster_print/supports/make.py"""
import glob, hashlib, json, os, subprocess, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D = ROOT + "/docs/next_version/faster_print/supports/"; J = json.load(open(D + "supports.json"))


def test_the_print_files_are_not_newer_than_the_pictures():
    old = [f for f, q in J["files"].items() if hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest() != q["sha256"]]
    assert not old, f"changed since the pictures were drawn, run supports/make.py: {old}"


def test_the_pages_say_the_measured_numbers():
    t = " ".join(subprocess.run(["pdftotext", "-layout", D + "TAKE_THE_SUPPORTS_OFF.pdf", "-"], capture_output=True, text=True, check=True).stdout.split()); n = J["numbers"]
    for w in (f"wall only {n['drill_leg_L_auger']['thin']} mm", f"thin part, {n['righting_leg']['neck']} mm", f"about {n['righting_leg']['N']}", f"8 small tabs, {n['frame']['tab']} mm", f"deep hole, {n['frame']['deep']} mm", "Glasses on", "Cut first, then pull"): assert w in t, w


def test_files_said_to_have_no_support_have_none():
    F = [f for p in ("base/print_sets/ready/**/*.3mf", "kedge/pack_v39/print_now/ready/*.3mf", "docs/next_version/drill_bite/plate/*.3mf", "docs/next_version/faster_print/print_these_next/**/*.3mf") for f in glob.glob(os.path.join(ROOT, p), recursive=True)]; assert len(F) > 40
    for f in F:
        with zipfile.ZipFile(f) as z: assert json.loads(z.read("Metadata/project_settings.config"))["enable_support"] == "0" and b'key="enable_support" value="1"' not in z.read("Metadata/model_settings.config"), f
