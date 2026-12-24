"""Plain names of the dart's print files (23 Dec 2026, Harry: plate letters say nothing). The scripts keep their short keys (slices.json,
print_report.json); every file and every text Harry sees uses the names here. The number in front is the print order."""
import round37 as R
FILES = {
    "0_PLA_fit_coupon": "1_dart_fit_test_PLA",
    "0b_TPU_fit_coupon_rings": "1_dart_fit_test_soft_pieces_TPU",
    "0c_PLA_socket_test": "1_dart_fit_test_socket_piece_only_PLA",
    "E_PLA_augers": "2_dart_drills_PLA",
    "T_PLA_test_build": "3_dart_test_build_PLA",
    "D_TPU_nose_clamps": "3_dart_soft_parts_TPU",
    "A_PPA-CF_real": "4_dart_real_black_parts_PPA-CF",
    "C_PETG_case": "5_dart_real_covers_PETG",
}
SAY = {"0": "fit test", "0b": "fit test, soft pieces", "0c": "fit test, socket piece", "E": "drills", "T": "test build", "D": "soft parts",
       "A": "real black parts", "C": "real covers"}
BRIM = {"A": 8, "C": 8, "T": 8, "E": 5}          # mm of brim on each plate (first letter of the key): sliced with it (sliceall37), said in every sheet
def stem(pk, key):
    """where the file lies, without .3mf. Print round 10: the three files that wait for the five measurements lie in the folder WAIT and nowhere else"""
    return f"{R.WAIT}/{R.PRINT_NOW[key]}" if R.ten(pk) and key in R.PRINT_NOW else FILES[key]
def path(pk, key): return f"{pk}/{stem(pk, key)}.3mf"
def say(key): return SAY[key.split("_")[0]]
