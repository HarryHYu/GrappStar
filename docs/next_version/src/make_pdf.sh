#!/bin/sh
# NEXT_VERSION.md to a PDF, to count the pages. usage: make_pdf.sh out.pdf
D=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); cp -r "$D/img" "$T/"; pandoc -f markdown-tex_math_dollars-citations "$D/NEXT_VERSION.md" -s --metadata title=" " -c "$D/src/page.css" --embed-resources --resource-path="$T" -o "$T/a.html" 2>/dev/null; sed -i 's#<h1 class="title"> </h1>##' "$T/a.html"
google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf="$1" "$T/a.html" >/dev/null 2>&1; pdfinfo "$1" | grep Pages; rm -rf "$T"
