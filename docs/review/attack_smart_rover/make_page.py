"""WEBCAM_PAGE.md -> WEBCAM_PAGE.pdf, one page, with the style of the safety cards.   python make_page.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../../safety"); import make_safety as M
M.HERE = H; M.fonts(); sys.exit(0 if M.make("WEBCAM_PAGE", False, 10.6, 10.2, True) else "longer than one page")
