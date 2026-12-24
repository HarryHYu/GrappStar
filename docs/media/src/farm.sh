#!/usr/bin/env bash
# Renders on any Linux machine with this repository. Nothing is written into the repository except the finished files in docs/media.
#   farm.sh NAME FIRST LAST     frames FIRST..LAST of a film  -> docs/media/film/parts/NAME_FIRST_LAST.mp4 (very good quality, to be joined)
#   farm.sh NAME all            the whole film                -> docs/media/film/NAME.mp4 and NAME.jpg (first picture shown on a page)
#   farm.sh join NAME           the parts of all machines     -> docs/media/film/NAME.mp4 and NAME.jpg
#   farm.sh line NAME           f_pull and b_shot: the thin line a little darker where it stands against the bright sky (join does it by itself)
#   farm.sh still NAME [W H SAMPLES]                          -> docs/media/NAME.jpg (the two cut-outs: NAME.png)
#   farm.sh cut15               15 seconds out of the finished films a to g (the ones named in cut15.py) and hero.jpg -> docs/media/film/cut15.mp4
#   farm.sh cut60               66 seconds with short lines of text, out of all finished films, launcher.jpg and rover_hero.jpg -> docs/media/film/cut60.mp4
#   farm.sh loop [dart|shot]    a film that runs in a circle for the top of a page, out of the finished films -> docs/media/film/loop_*.mp4 and jpg
#   farm.sh list                names, number of frames
# Work folder (Python, frames): GS_WORK, else ~/gs_render. Frames that are there already are not rendered again, so it can be started again after a stop.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export GS_REPO="${GS_REPO:-$(cd "$HERE/../../.." && pwd)}"; export PYTHONDONTWRITEBYTECODE=1
W="${GS_WORK:-$HOME/gs_render}"; export GS_FRAMES="${GS_FRAMES:-$W/frames}"; V="$W/venv"; MEDIA="$GS_REPO/docs/media"; FILM="$MEDIA/film"; TH="${GS_THREADS:-$(nproc)}"; FF="ffmpeg -hide_banner -loglevel error -y"
mkdir -p "$W" "$GS_FRAMES" "$FILM/parts"

setup() {
  local need=""; command -v ffmpeg >/dev/null || need="ffmpeg"
  for l in libXi.so.6 libXrender.so.1 libXfixes.so.3 libxkbcommon.so.0 libSM.so.6 libGL.so.1; do ldconfig -p | grep -q "$l" || need="$need libxi6 libxrender1 libxfixes3 libxkbcommon0 libsm6 libgl1"; done
  if [ -n "$need" ]; then (apt-get update -qq && apt-get install -y -qq $need) || echo "could not install: $need"; fi
  if [ ! -e "$V/ok" ]; then
    if command -v uv >/dev/null; then uv venv --python 3.13 "$V" --allow-existing; uv pip install -q --python "$V/bin/python" -r "$HERE/requirements.txt"
    else python3.13 -m venv "$V"; "$V/bin/pip" install -q -r "$HERE/requirements.txt"; fi
    "$V/bin/python" -c "import bpy; print('Blender', bpy.app.version_string)"; touch "$V/ok"
  fi
}
py() { "$V/bin/python" -B "$@"; }
case " $* " in *" turn_launcher "*) export GS_DATA="$HERE/data/today" ;; *" i_build_launcher "*|*" j_gears "*) [ -f "$HERE/data/final/base.json" ] && export GS_DATA="$HERE/data/final" ;; *" h_build_dart2 "*|*" m_glass_launcher "*|*" i_build_launcher2 "*) [ -f "$HERE/data/last/base.json" ] && export GS_DATA="$HERE/data/last" ;; esac      # these films show the launcher with its last changes; the others stay with the shapes they were begun with
case " $* " in *" b_shot2 "*|*" j_gears "*|*" m_glass_launcher "*|*" rover_shot "*) export GS_MISSION="$HERE/data/springs" ;; esac      # the four that show the shot: today's springs, 7.3 m/s. The others show nothing of it and were set up for the older data
final() {   # $1 = input arguments for ffmpeg, $2 = name: the file for the web, under 5 MB
  local q; for q in 19 21 23 25 27; do $FF $1 -c:v libx264 -preset slow -crf $q -pix_fmt yuv420p -movflags +faststart -metadata comment="${TAG:-}" -an "$FILM/$2.mp4"; [ "$(stat -c %s "$FILM/$2.mp4")" -lt 4900000 ] && break; done
  $FF -i "$FILM/$2.mp4" -vf "select=eq(n\,$(py "$HERE/films.py" poster "$2"))" -frames:v 1 -q:v 3 "$FILM/$2.jpg"; ls -la "$FILM/$2.mp4" "$FILM/$2.jpg"
}
line() {   # $1 = name, $2 = film or list of its parts: pictures with the darker line, then the film
  local O="$W/line/$1"; rm -rf "$O"; [ -f "$HERE/data/line_$1.npz" ] || py "$HERE/skyline.py" masks "$1" threads="$TH" tmp="$W/line"
  py "$HERE/skyline.py" apply "$1" "$2" "$O"; TAG="line against the sky made darker" final "-framerate 24 -i $O/%04d.png" "$1"; rm -rf "$O"
}
frames() { local k; for k in 1 2 3 4; do py "$HERE/films.py" "$1" threads="$TH" from="$2" to="$3" && return 0; echo "again ($k)"; done; return 1; }

case "${1:-}" in
  list) setup; py "$HERE/films.py" list ;;
  still) setup; N="$2"; shift 2; DW=2880; DH=1620; [ "$N" = hero_tall ] && { DW=1620; DH=2880; }; case "$N" in *cutout) py "$HERE/shots.py" "$N" "$MEDIA/$N.png" ${1:-2400} ${2:-1800} ${3:-128} threads="$TH" cut=1 ;;
         *) mkdir -p "$W/still"; py "$HERE/shots.py" "$N" "$W/still/$N.png" ${1:-$DW} ${2:-$DH} ${3:-128} threads="$TH"; $FF -i "$W/still/$N.png" -pix_fmt yuvj444p -q:v 2 "$MEDIA/$N.jpg"; ls -la "$MEDIA/$N.jpg" ;; esac ;;
  join) setup; N="$2"; L="$W/join_$N.txt"; ls "$FILM/parts/$N"_[0-9]*.mp4 | sort | sed "s/^/file '/; s/$/'/" > "$L"; cat "$L"; py "$HERE/films.py" checkparts "$N" "$FILM/parts"
        if [ -f "$HERE/data/line_$N.npz" ]; then line "$N" "$L"
        elif grep -q "$N=" "$HERE/treetops.py"; then O="$W/trees/$N"; rm -rf "$O"; py "$HERE/treetops.py" "$N" "$O"; final "-framerate 24 -i $O/%04d.png" "$N"; rm -rf "$O"; else final "-f concat -safe 0 -i $L" "$N"; fi ;;
  line) setup; N="$2"; if ffprobe -v error -show_entries format_tags=comment -of csv=p=0 "$FILM/$N.mp4" | grep -q "line against the sky"; then echo "$N: done already"; else line "$N" "$FILM/$N.mp4"; fi ;;
  cut15) setup; py "$HERE/cut15.py"; ls -la "$FILM/cut15.mp4" ;;
  cut60) setup; py "$HERE/cut60.py" ;;
  loop) setup; py "$HERE/loop.py" "${2:-dart}" ;;
  "") sed -n 2,13p "$0" ;;
  *) setup; N="$1"; LAST=$(( $(py "$HERE/films.py" count "$N") - 1 ))
     if [ "$2" = all ]; then frames "$N" 0 $LAST; final "-framerate 24 -i $GS_FRAMES/$N/%04d.png" "$N"; [ ! -f "$HERE/data/line_$N.npz" ] || line "$N" "$FILM/$N.mp4"
     else A=$2; B=$(( $3 > LAST ? LAST : $3 )); frames "$N" "$A" "$B"; O="$FILM/parts/$(printf '%s_%04d_%04d.mp4' "$N" "$A" "$B")"
       $FF -framerate 24 -start_number "$A" -i "$GS_FRAMES/$N/%04d.png" -frames:v $((B - A + 1)) -c:v libx264 -preset medium -crf 13 -pix_fmt yuv420p "$O"; ls -la "$O"; fi ;;
esac
