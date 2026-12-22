"""Plain names of the dart's print files (23 Dec 2026, Harry: plate letters say nothing). The scripts keep their short keys (slices.json,
print_report.json); every file and every text Harry sees uses the names here. The number in front is the print order."""
FILES = {
    "0_PLA_fit_coupon": "1_dart_fit_test_PLA",
    "0b_TPU_fit_coupon_rings": "1_dart_fit_test_soft_pieces_TPU",
    "0c_PLA_socket_test": "1_dart_fit_test_socket_piece_only_PLA",
    "E_PLA_augers": "2_dart_drills_PLA",
    "T_PLA_fit_test": "3_dart_test_body_PLA",
    "U_PLA_fit_test": "3_dart_test_moving_parts_PLA",
    "D_TPU_nose_clamps_plugs": "3_dart_soft_parts_TPU",
    "B_PPA-CF_parts": "4_dart_real_small_parts_PPA-CF",
    "A_PPA-CF_frame_leg": "5_dart_real_frame_and_leg_PPA-CF",
    "C_PETG_case": "6_dart_real_covers_PETG",
}
SAY = {"0": "fit test", "0b": "fit test, soft pieces", "0c": "fit test, socket piece", "E": "drills", "T": "test body", "U": "test moving parts", "D": "soft parts",
       "B": "real small parts", "A": "real frame and leg", "C": "real covers"}
def path(pk, key): return f"{pk}/{FILES[key]}.3mf"
def say(key): return SAY[key.split("_")[0]]
