"""python -m unittest test_car_film     (draws two short films; nothing here is a measurement)"""
import csv, os, shutil, tempfile, unittest
import cv2
import numpy as np
import car_film as C
import made_car_films as M


class Films(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        cls.path = os.path.join(cls.d, "a.mp4")
        cls.true = M.make(cls.path, 0, False, seconds=3.0)          # seed 0: a plain drive
        seen, cls.fps = C.watch(cls.path, 50)
        cls.rows = C.numbers(seen, cls.fps, 50)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d)

    def test_speeds_of_a_plain_drive(self):
        late = [r for r in self.rows if 1.6 <= r["t_s"] <= 2.7]
        v = self.true["ground"][-1]
        for r in late:
            self.assertIsNotNone(r["wheel"]); self.assertIsNotNone(r["ground"])
            self.assertLess(abs(r["wheel"] - v), 0.1 * v)
            self.assertLess(abs(r["ground"] - v), 0.1 * v)

    def test_log_has_the_columns_of_the_alarm(self):
        out = os.path.join(self.d, "drive.csv"); C.write(self.rows, out)
        with open(out) as f: rows = list(csv.DictReader(f))
        self.assertTrue({"t_s", "wheel_mm_s", "ground_mm_s"} <= set(rows[0]))
        for r in rows: int(r["wheel_mm_s"])                          # the alarm's program needs a whole number in every line

    def test_no_stick_no_number(self):
        path = os.path.join(self.d, "empty.mp4")
        v = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 480))
        for _ in range(30): v.write(np.full((480, 640, 3), 120, np.uint8))
        v.release()
        seen, fps = C.watch(path, 50)
        rows = C.numbers(seen, fps, 50)
        self.assertTrue(all(r["wheel"] is None and r["ground"] is None and r["sink"] is None for r in rows))
        out = os.path.join(self.d, "no.csv"); C.write(rows, out)
        with open(out) as f: lines = list(csv.DictReader(f))
        self.assertTrue(all(l["wheel_known"] == "0" and l["ground_mm_s"] == "" for l in lines))


if __name__ == "__main__":
    unittest.main()
