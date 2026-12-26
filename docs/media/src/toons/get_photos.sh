#!/usr/bin/env bash
# Fetches the photos of act 1 into the work folder (never into git). Credits, pages and what is seen: PHOTOS.md.  get_photos.sh [folder]
set -euo pipefail
D="${1:-${GS_PHOTOS:-${GS_WORK:-$HOME/gs_render}/nasa}}"; mkdir -p "$D"
for k in PIA04995 PIA07997 PIA12102 PIA12002 PIA12007 PIA11990 PIA12473 PIA17760 PIA12203 KSC-03pd0787 KSC-03pd0885 KSC-03pd0916 KSC-03pd1901 KSC-03pd1902; do
  [ -s "$D/$k.jpg" ] && continue
  for q in orig large medium; do curl -fsSL --retry 4 -A "Mozilla/5.0" -o "$D/$k.part" "https://images-assets.nasa.gov/image/$k/$k~$q.jpg" 2>/dev/null && break; done
  mv "$D/$k.part" "$D/$k.jpg"; echo "$k"
done
