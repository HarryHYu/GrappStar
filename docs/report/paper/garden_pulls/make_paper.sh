#!/bin/sh
# ./make_paper.sh                      the registered plan with gaps: garden_pulls.pdf
# python3 fill.py my_pulls.csv         after the test: fills the gaps from the saved table, and calls this script with the folder "real"
# python3 fill.py PRETEND_table.csv    a try with invented numbers: PRETEND_do_not_keep.pdf (git ignores it)
set -e; cd "$(dirname "$0")"; D="${1:-none}"; N=garden_pulls; [ "$D" = none ] || N=garden_pulls_filled; case "$D" in pretend*) N=PRETEND_do_not_keep;; esac
latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname=$N -usepretex="\\def\\resultsdir{$D}" garden_pulls.tex > build.log 2>&1 || { tail -40 build.log; exit 1; }
grep -E "Warning.*(undefined|multiply)|Overfull .*[0-9]{2,}\." $N.log || true
latexmk -c -jobname=$N garden_pulls.tex >/dev/null 2>&1; rm -f build.log; echo "$N.pdf: $(pdfinfo $N.pdf | grep Pages)"
