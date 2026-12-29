"""python -m unittest test_any_film      (about a minute; needs ffmpeg for the drawn films)"""
import os, shutil, tempfile, unittest
try: import cv2
except ImportError: raise unittest.SkipTest("can not run here: needs OpenCV (pip install opencv-python-headless)")
import numpy as np
import digits as D
import made_any_films as M
import any_film as R
import spring as S


class Digits(unittest.TestCase):
    def test_both_readers_on_clean_digits(self):
        net = D.Net()
        for d in range(10):
            for slant in (0.0, 0.08):
                crop = D.tight(D.draw(d, height=90, slant=slant)).astype(np.float32) / 255
                p = net([D.fit(crop)])[0]
                self.assertEqual(int(p.argmax()), d)
                if slant == 0: self.assertEqual(D.bars(crop)[0], d)

    def test_half_lit_bar_is_not_guessed(self):
        im = D.draw(8, height=100).astype(np.float32) / 255
        crop = D.tight((im * 255).astype(np.uint8)).astype(np.float32) / 255
        h, w = crop.shape
        crop[int(h * .16):int(h * .40), int(w * .7):] *= 0.5          # one bar fading, as while the number changes
        d, _ = D.bars(np.where(crop > 0.45, crop, 0))
        self.assertIn(d, (None, 6))


class Judging(unittest.TestCase):
    def reading(self, text, decimals=2, unit="kg"):
        r = R.Reading(""); r.text, r.decimals, r.unit = text, decimals, unit
        return r

    def test_single_picture_is_not_believed(self):
        reads = [self.reading("512")] * 5 + [self.reading("912")] + [self.reading("512")] * 5
        values = R.decide(reads)[0]
        self.assertIsNone(values[5]); self.assertEqual(values[4], 5.12)

    def test_lost_first_digit(self):
        reads = [self.reading("1235")] * 6 + [self.reading("235")] * 3 + [self.reading("1235")] * 6
        values = R.decide(reads)[0]
        self.assertTrue(all(v is None for v in values[6:9]))

    def test_no_unit_no_kilograms(self):
        self.assertIsNone(R.decide([self.reading("512", unit=None)] * 5)[3])

    def test_person_corrects(self):
        values, why = R.decide([R.Reading("unclear digit")] * 3, corrections={"1": "4,20"})[:2]
        self.assertEqual(values, [None, 4.2, None]); self.assertEqual(why[1], "typed by a person")

    def test_value_after_slipping(self):
        v = [1.0] * 30 + [8.0] * 10 + [3.0] * 90
        s = R.summarise(v, 30, "kg")
        self.assertEqual((s["peak"], s["after"]), (8.0, 3.0))


class Films(unittest.TestCase):
    def test_easy_film_no_wrong_number(self):
        d = tempfile.mkdtemp()
        try:
            row = M.one((0, d, 90))
            self.assertEqual(row["wrong"], 0)
            self.assertGreater(row["right"], 40)
            for name in ("table.csv", "curve.png", "review.html", "summary.txt", "peak.jpg"):
                self.assertTrue(os.path.exists(os.path.join(d, "film_000_result", name)), name)
        finally:
            shutil.rmtree(d)

    def test_spring_with_two_dots(self):
        d = tempfile.mkdtemp()
        try:
            path = os.path.join(d, "s.mp4")
            w = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 480))
            stretch = [100] * 45 + [200] * 45 + list(range(200, 260, 2)) + [260] * 30       # 0 kg, 2 kg, then a pull to 3.2 kg
            for s in stretch:
                im = np.full((480, 640, 3), 190, np.uint8)
                cv2.circle(im, (320, 80), 14, (30, 30, 220), -1); cv2.circle(im, (320, 80 + s), 14, (40, 170, 40), -1)
                w.write(im)
            w.release()
            dist, fps = S.distances(path)
            kg, note = S.convert(dist, fps, [(0.7, 0.0), (2.2, 2.0)])
            self.assertAlmostEqual(kg[-1], 3.2, delta=0.1)
            self.assertEqual(note[-1], "beyond calibration")
        finally:
            shutil.rmtree(d)


class Folder(unittest.TestCase):
    def test_folder_table_has_the_columns_and_no_doubtful_number(self):
        import csv, os, shutil, subprocess, tempfile, cv2
        d = tempfile.mkdtemp()
        try:
            v = cv2.VideoWriter(os.path.join(d, "IMG_1.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 480))
            for _ in range(20): v.write(np.full((480, 640, 3), 90, np.uint8))
            v.release()
            rows = R.folder(d)
            with open(os.path.join(d, "CHECK_FIRST_T2_pull_out.csv"), encoding="utf-8") as f: table = list(csv.DictReader(f))
            self.assertEqual(table[0]["film"], "IMG_1.mp4")
            self.assertEqual(table[0]["peak_kg"], "")                # nothing to read: no number
            self.assertIn("by eye", table[0]["note"])
            self.assertIn("stopped_by", table[0])
        finally:
            shutil.rmtree(d)

    def test_a_doubtful_highest_value_is_not_put_in_the_table(self):
        s = dict(peak=3.0, doubt_near_peak=0, blind=0.0)
        self.assertAlmostEqual(R.surely_highest(dict(summary=s, unit="kg")), 3.0)
        self.assertIsNone(R.surely_highest(dict(summary=dict(s, doubt_near_peak=2), unit="kg")))
        self.assertIsNone(R.surely_highest(dict(summary=dict(s, blind=1.0), unit="kg")))
        self.assertIsNone(R.surely_highest(dict(summary=s, unit=None)))


if __name__ == "__main__":
    unittest.main()
