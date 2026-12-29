"""FORECAST_ONE_DRILL.pdf is the short page of FORECAST_ONE_DRILL.md: every cell of the table and the stop rule must stand in both."""
import os, re, shutil, subprocess
import pytest
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report", "paper", "second_method")
if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils", allow_module_level=True)
CELL = re.compile(r"\d+\.\d N, \d+ g \(\d+ to \d+\)")


def both():
    md = open(os.path.join(D, "FORECAST_ONE_DRILL.md"), encoding="utf-8").read().replace("*", "")
    pdf = subprocess.run(["pdftotext", "-layout", os.path.join(D, "FORECAST_ONE_DRILL.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    return " ".join(md.split()), " ".join(pdf.split())


def test_every_cell_is_the_same():
    md, pdf = both(); assert len(CELL.findall(md)) == 48 and CELL.findall(md) == CELL.findall(pdf)


def test_both_say_the_same_stop():
    for text in both(): assert "Stop at 1.5 kg" in text and "still in at 1.5 kg" in text and "Stop at 3 kg" not in text
