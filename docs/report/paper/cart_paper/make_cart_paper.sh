#!/bin/sh
# ./make_cart_paper.sh            the paper with gaps: cart_paper.pdf. No pretend number gets into it
# ./make_cart_paper.sh pretend    a filled try with invented data, only to look at: PRETEND_do_not_keep.pdf (git ignores it)
# ./make_cart_paper.sh real       filled with your results in the folder real: cart_paper_filled.pdf
set -e; cd "$(dirname "$0")"; D="${1:-none}"; N=cart_paper; [ "$D" = none ] || N=cart_paper_filled; case "$D" in pretend*) N=PRETEND_do_not_keep;; esac
latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname=$N -usepretex="\\def\\resultsdir{$D}" cart_paper.tex > build.log 2>&1 || { tail -40 build.log; exit 1; }
grep -E "Warning.*(undefined|multiply)|Overfull .*[0-9]{2,}\." $N.log || true
latexmk -c -jobname=$N cart_paper.tex >/dev/null 2>&1; rm -f build.log; echo "$N.pdf: $(pdfinfo $N.pdf | grep Pages)"
