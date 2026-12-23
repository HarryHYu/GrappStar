#!/bin/sh
# ./make_paper.sh                     the paper with gaps: paper.pdf
# ./make_paper.sh ../experiment/OUT   the same paper filled with the results in OUT: paper_filled.pdf
set -e; cd "$(dirname "$0")"; D="${1:-none}"; N=paper; [ "$D" = none ] || N=paper_filled
python3 - <<'P'
import csv
g=r"\gapx"
R={(r["state"],int(r["width"])):f"{float(r['best']):.0f} ({float(r['low']):.0f}--{float(r['high']):.0f})" for r in csv.DictReader(open("../experiment/predictions.csv"))}
open("table_pulls_empty.tex","w").write("".join(f"{n} & {w} & {c} & {R[k,c]} & {R[k,w]} & {g} & {g} & {g} \\\\\n" for k,n in (("dug","dug over"),("left","left alone")) for w,c in ((16,12),(24,16))))
P
latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname=$N -usepretex="\\def\\resultsdir{$D}" paper.tex > build.log 2>&1 || { tail -40 build.log; exit 1; }
grep -E "Warning.*(undefined|multiply)|Overfull .*[0-9]{2,}\." $N.log || true
latexmk -c -jobname=$N paper.tex >/dev/null 2>&1; rm -f $N.bbl build.log; echo "$N.pdf: $(pdfinfo $N.pdf | grep Pages)"
