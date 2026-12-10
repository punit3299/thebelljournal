#!/bin/sh
# usage: assemble.sh <dir> <prefix> <count> <narr.mp3> <out.mp4>
set -e
cd "$1"; P="$2"; N="$3"; NARR="$4"; OUT="$5"
: > "$P.silentlist.txt"
i=0; while [ $i -lt $N ]; do echo "file '$P""_s$i.mp4'" >> "$P.silentlist.txt"; i=$((i+1)); done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$P.silentlist.txt" -c:v copy "$P""_silent_final.mp4"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P""_silent_final.mp4")
FADE=$(python3 -c "print(round(float('$D')-1.5,2))")
ffmpeg -y -loglevel error -i "$P""_silent_final.mp4" -i "$NARR" -i ${BG:-../assets/bg_track.m4a} -filter_complex "[1:a]volume=1.0[n];[2:a]volume=0.10[b];[n][b]amix=inputs=2:duration=first:normalize=0,afade=t=out:st=$FADE:d=1.5[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 128k -shortest "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
