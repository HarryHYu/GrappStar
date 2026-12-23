#!/bin/sh
# WEEKEND_TEST.md to WEEKEND_TEST.pdf (2 pages)
D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d)
pandoc -f markdown-tex_math_dollars-citations-implicit_figures "$D/WEEKEND_TEST.md" -s --metadata title=" " -c "$D/page.css" --embed-resources --resource-path="$D" -o "$T/a.html" 2>/dev/null; sed -i 's#<h1 class="title"> </h1>##; s#<colgroup>#<colgroup hidden>#' "$T/a.html"
google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf="$D/WEEKEND_TEST.pdf" "$T/a.html" >/dev/null 2>&1; pdfinfo "$D/WEEKEND_TEST.pdf" | grep Pages; rm -rf "$T"
