#!/bin/bash
# A computer that only renders:   nohup bash docs/media/src/toons/farm_toons.sh BRANCH "SHOT FROM TO" ["SHOT FROM TO" ...] > ~/gs_render/farm.log 2>&1 &
# Renders in pieces of 48 pictures, packs every piece and pushes it to BRANCH at once. Can be started again: finished pictures and pieces are left alone.
set -u
B="$1"; shift; cd "$(dirname "$0")"; T=$(git rev-parse --show-toplevel); PY=~/gs_render/venv/bin/python; [ -x "$PY" ] || bash ../farm.sh list > /dev/null || { echo "FAILED: setup"; exit 1; }
for j in "$@"; do set -- $j; S=$1; A=$2; E=$3
  while [ "$A" -le "$E" ]; do Z=$((A + 47)); [ $((E - Z)) -lt 12 ] && Z=$E; F="$T/docs/media/film/parts/toons/$(printf '%s_%04d_%04d' "$S" "$A" "$Z")"
    if [ ! -f "$F.mp4" ]; then
      $PY -B film.py render "$S" from=$A to=$Z > ~/gs_render/last.log 2>&1 && $PY -B film.py pack "$S" from=$A to=$Z || { echo "FAILED: $S $A $Z"; tail -5 ~/gs_render/last.log; exit 1; }
      git -C "$T" add -f "$F.mp4" "$F.json"; git -C "$T" commit -q -m "Film pictures: $S $A to $Z" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" -- "$F.mp4" "$F.json"
      for k in 1 2 3 4 5; do git -C "$T" push -q origin "HEAD:refs/heads/$B" && break; echo "push again"; sleep $((k * 15)); done
    fi
    echo "$(date +%H:%M) done: $S $A $Z"; A=$((Z + 1)); done; done
echo "ALL DONE"
