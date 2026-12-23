#!/bin/sh
# ./make_paper.sh                     the paper with gaps: paper.pdf
# ./make_paper.sh ../experiment/OUT   the same paper filled with the results in OUT: paper_filled.pdf
set -e; cd "$(dirname "$0")"; D="${1:-none}"; N=paper; [ "$D" = none ] || N=paper_filled
python3 - <<'P'
import csv
g=r"\gapx"
open("table_pulls_empty.tex","w").write("".join(f"{'dug over' if r['state']=='dug' else 'left alone'} & {r['width']} & {r['depth']} & {float(r['best']):.0f} ({float(r['low']):.0f}--{float(r['high']):.0f}) & {g} & {g} \\\\\n" for r in csv.DictReader(open("../experiment/predictions.csv"))))
P
latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname=$N -usepretex="\\def\\resultsdir{$D}" paper.tex > build.log 2>&1 || { tail -40 build.log; exit 1; }
grep -E "Warning.*(undefined|multiply)|Overfull .*[0-9]{2,}\." $N.log || true
latexmk -c -jobname=$N paper.tex >/dev/null 2>&1; rm -f $N.bbl build.log; echo "$N.pdf: $(pdfinfo $N.pdf | grep Pages)"
