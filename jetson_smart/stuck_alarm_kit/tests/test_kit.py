import ast
import io
import os
import random
import shutil
import subprocess
import sys

import pytest

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, KIT)
import false_alarms as F  # noqa: E402
import replay as R  # noqa: E402
from stuck_alarm import StuckAlarm  # noqa: E402

NAMES = {"fine": 0, "slipping": 1, "stop now": 2}
HOST = r"""
#include <cstdio>
#include <cstdlib>
#include "StuckAlarm.h"
int main() {                      // one "wheel ground" a line; a line "reset" begins a new drive
  StuckAlarm a; char line[64]; int w, g;
  while (std::fgets(line, sizeof line, stdin)) {
    if (std::sscanf(line, "%d %d", &w, &g) == 2) { int s = a.update((int16_t)w, (int16_t)g); std::printf("%d %d\n", s, (int)a.sure); }
    else a.reset();
  }
}
"""


def vectors():
    """the test numbers: written ones at every edge, then made-up and wild drives. None = ground not known"""
    fixed = [[(200, 190)] * 30, [(200, 190)] * 20 + [(200, 10)] * 30, [(200, 100)] * 30, [(200, 99)] * 30, [(200, 30)] * 30, [(200, 29)] * 30,
             [(-200, -190)] * 20 + [(-200, 0)] * 20, [(200, -50)] * 30, [(29, 0)] * 30, [(30, 0)] * 30, [(200, None)] * 30,
             [(200, 0)] * 15 + [(0, 0)] + [(200, 0)] * 15, [(32767, -32767)] * 30, [(200, 0), (200, None)] * 30]
    wild = []
    for k in range(300):
        r = random.Random(k)
        wild.append([(r.choice([0, 29, 30, 200, -200, r.randrange(-900, 900)]), r.choice([None, 0, r.randrange(-900, 900), 100])) for _ in range(120)])
    fixed += [[(w, g) for _, w, g in R.read(os.path.join(KIT, "tricky", n))] for n in sorted(os.listdir(os.path.join(KIT, "tricky")))]
    for k in range(200):                  # small numbers: creeping, changes of direction, holes
        r = random.Random(1000 + k)
        w = r.choice([12, 25, -25, 200])
        fixed.append([(w if r.random() < .97 else -w, r.choice([None, 0, 5, w, w // 3, w // 3, 60])) for _ in range(150)])
    return fixed + wild + [F.drive(k, dig=k % 2 == 0, seconds=30)[0] for k in range(100)]


def test_python_and_arduino_give_the_same_answers(tmp_path):
    gxx = shutil.which("g++")
    if not gxx:
        pytest.skip("no g++ here")
    (tmp_path / "host.cpp").write_text(HOST)
    exe = str(tmp_path / "host")
    subprocess.run([gxx, "-std=c++11", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(KIT, "arduino", "stuck_alarm"), str(tmp_path / "host.cpp"), "-o", exe], check=True)
    feed, want = [], []
    for drive in vectors():
        feed.append("reset")
        a = StuckAlarm()
        for w, g in drive:
            s = a.update(w, g)
            feed.append(f"{w} {-32768 if g is None else g}")
            want.append(f"{NAMES[s]} {int(a.sure)}")
    got = subprocess.run([exe], input="\n".join(feed) + "\n", capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
    assert len(got) == len(want) > 40000
    assert got == want
    assert {x[0] for x in want} == {"0", "1", "2"}


def states(pairs):
    a = StuckAlarm()
    return [a.update(w, g) for w, g in pairs]


def test_the_rule():
    assert set(states([(200, 190)] * 50)) == {"fine"}
    assert set(states([(200, 101)] * 50)) == {"fine"}                    # just under half lost
    s = states([(200, 190)] * 20 + [(200, 40)] * 40)
    assert s.index("slipping") < s.index("stop now") and s[-1] == "stop now"
    assert set(states([(200, None)] * 40)) == {"fine"}                   # not known: it says nothing
    assert set(states([(0, 0)] * 40)) == {"fine"}
    assert states([(-200, -190)] * 40)[-1] == "fine" and states([(-200, 0)] * 40)[-1] == "stop now"    # backwards too


def test_the_log_reader(tmp_path, capsys):
    p = tmp_path / "a.csv"
    p.write_text("t_s,wheel_mm_s,ground_mm_s\n" + "".join(f"{i / 10:.1f},200,{190 if i < 50 else 5}\n" for i in range(120)))
    events = R.replay(R.read(str(p)))
    assert [e[1] for e in events] == ["slipping", "stop now", "end"] and 5.0 < events[0][0] < 6.5
    assert events[-1][3][0] <= events[-1][3][1] and events[-1][2] > events[0][2]
    assert R.main([str(p), "--ribs"]) == 0 and "STOP NOW" in capsys.readouterr().out


def test_the_example_log_has_an_alarm():
    events = R.replay(R.read(os.path.join(KIT, "logs", "example_made_up.csv")))
    assert any(e[1] == "stop now" for e in events)


def test_nothing_to_install():
    for name in ("stuck_alarm.py", "replay.py", "false_alarms.py"):
        tree = ast.parse(open(os.path.join(KIT, name)).read())
        top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        used = {(n.module if isinstance(n, ast.ImportFrom) else a.name).split(".")[0] for n in top for a in n.names}
        assert used <= set(sys.stdlib_module_names) | {"stuck_alarm"}, name


def test_the_pretend_drives_give_the_table_its_order():
    hard, digs = [F.drive(i) for i in range(60)], [F.drive(10000 + i, dig=True) for i in range(60)]
    loose, strict = F.judge(dict(lost=30, hold=1), hard, digs), F.judge(dict(lost=70, hold=6), hard, digs)
    assert loose[0] > strict[0] and strict[2] > 90


def test_the_webcam_way_on_drawn_pictures():
    pytest.importorskip("cv2")
    sys.path.insert(0, os.path.join(KIT, "..", "stuck_alarm"))
    import eye as E
    import try_alarm as T
    import webcam_log as W
    plan = [(3.0, .2, None), (3.0, .01, None)]
    out = io.StringIO()
    s = W.log_from(((img, t) for img, t, _ in T.demo_pictures(plan)), E.eye(), .2, out)
    assert set(s[10:28]) == {"fine"} and s[-1] == "stop now" and out.getvalue().startswith("t_s,wheel_mm_s,ground_mm_s,state")


# the right answer for each drive in tricky/; the last four are answers the program still gets WRONG, see TRICKY.md
TRICKY = {"01_creeping_on_a_slope": True, "02_stuck_from_the_start": True, "03_sliding_back_uphill": True, "04_start_from_standstill": False,
          "05_braking_downhill": False, "07_reverse_without_stopping": False, "09_stuck_but_data_has_holes": True, "12_half_a_second_missing": True,
          "06_bump_of_half_a_second": True, "08_ground_sensor_frozen_low": True, "10_wheel_sensor_frozen": True, "11_one_other_wheel_spins": False}


@pytest.mark.parametrize("name, shouts", TRICKY.items())
def test_the_tricky_drives(name, shouts):
    path = os.path.join(KIT, "tricky", name + ".csv")
    assert any(s != "fine" for s in states([(w, g) for _, w, g in R.read(path)])) == shouts
    assert R.main([path]) == 0
