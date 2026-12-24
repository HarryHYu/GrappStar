"""The page with the dart's sizes says what the shapes say. Red: python3 docs/build/dart_drawing/make.py"""
import importlib.util, pathlib, re, subprocess, pytest
pytest.importorskip("numba"); D = pathlib.Path(__file__).parent / "dart_drawing"


def test_sizes_on_the_page():
    s = importlib.util.spec_from_file_location("dart_drawing", D / "make.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); z = m.sizes()
    t = " ".join(subprocess.run(["pdftotext", "-layout", str(D / "DART_SIZES.pdf"), "-"], capture_output=True, text=True, check=True).stdout.split())
    for w in (f"{z['length']:.0f} mm", f"{z['width']:.0f} mm", f"{z['height']:.0f} mm", f"drill {z['thread']:.0f} mm thick", f"{z['apart']:.0f} mm", f"{z['deep']:.1f} mm", f"{z['angle']:.0f}°", f"{z['arm']:.0f} mm from the axle", f"{z['axle']:.0f} mm to the arms", f"{z['rope']:.0f} mm", f"Weight {z['mass']:.0f} g"): assert w in t, w
