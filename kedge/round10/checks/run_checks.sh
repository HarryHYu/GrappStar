#!/bin/bash
# all checks of round 10, one after the other, one core, at most 3 GB, about 1 hour. The build (out38) must exist.   kedge/round10/checks/run_checks.sh
C="$(cd "$(dirname "$0")" && pwd)"; KD="$(cd "$C/../.." && pwd)"; O=$KD/out38; O7=$KD/out37; cd "$C"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 GRAPPSTAR_BUILD=D51; PY="nice -n 10 $KD/.venv/bin/python -W ignore"
$PY what_changed.py $O > what_changed.txt 2>&1
$PY walls_new.py $O > walls_new.txt 2>&1
(echo TODAY; $PY hook_ends.py $O7; $PY tail_block_joint.py $O7; echo NEXT ROUND; $PY hook_ends.py $O; $PY tail_block_joint.py $O) > corners.txt 2>&1
(echo TODAY; $PY drill_any_turn.py $O7; echo NEXT ROUND; $PY drill_any_turn.py $O; $PY drill_turns.py $O) > drill_way_out.txt 2>&1
$PY turn_marks.py $O7 > turn_marks_today.txt 2>&1
$PY stop_sum.py > stop_sum.txt 2>&1; $PY drill_drive.py > drill_strength.txt 2>&1
for b in 0 1; do for p in drill_leg_L_auger drill_leg_L frame; do for o in $O7 $O; do BR=$b $PY support_inside.py $o $p; done; done; done > support.txt 2>&1
(cd $KD/../base; $PY $C/launcher_new.py $O) > launcher_new.txt 2>&1
