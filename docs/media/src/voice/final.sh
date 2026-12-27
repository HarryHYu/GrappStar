set -e
V=$1; KW=$2; OUT="$3"; O=/tmp/claude-0/s/393167444950/scratchpad/film_send2
v/bin/python mix.py $V mixA.wav "$KW" ${4:-0}; g=$(ffmpeg -hide_banner -i mixA.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print -15.0-$2}'); ffmpeg -v error -y -i mixA.wav -af "volume=${g}dB,alimiter=limit=0.82:attack=3:release=80:level=false,aresample=48000" -c:a pcm_s16le m.wav
ffmpeg -hide_banner -i m.wav -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E " I:|Peak:"; ffmpeg -v error -y -i "$O/GrappStar film (small, for your phone).mp4" -i m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O/$OUT"; ffprobe -v error -show_entries stream=codec_type,duration:format=size -of csv=p=0 "$O/$OUT"
