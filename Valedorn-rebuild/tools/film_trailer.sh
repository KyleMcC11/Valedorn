#!/bin/bash
# Films the trailer's parts side by side and joins them. bash tools/film_trailer.sh <godot> <folder> [parts...]
# Then: python3 tools/mix_trailer.py <folder>
G=$1; O=$2; shift 2; cd "$(dirname "$0")/.."; ALL="opening moving duels seals ending"; P=${*:-$ALL}
for p in $P; do (
	rm -rf "$O/$p"; mkdir -p "$O/$p/home"
	HOME="$O/$p/home" timeout ${LIMIT:-900} xvfb-run -a -s "-screen 0 1280x720x24" "$G" --rendering-driver opengl3 --write-movie "$O/$p/f.png" --fixed-fps 60 res://tests/film_trailer.tscn -- $p > "$O/$p.log" 2>&1
	ffmpeg -y -loglevel error -framerate 60 -start_number 30 -i "$O/$p/f%08d.png" -ss 0.5 -i "$O/$p/f.wav" -c:v ffv1 -pix_fmt bgr0 -c:a pcm_s16le -shortest "$O/$p.avi"
	echo $(( $(ls "$O/$p" | grep -c png) - 30 )) > "$O/$p.n"; rm -rf "$O/$p" ) & done; wait
grep -hA1 "SCRIPT ERROR" $(for p in $P; do echo "$O/$p.log"; done) | sort | uniq -c | head
rm -f "$O/list" "$O/raw.log"; T=0
for p in $ALL; do [ -f "$O/$p.avi" ] || exit 0; echo "file '$O/$p.avi'" >> "$O/list"
	grep MARK "$O/$p.log" | awk -v t=$T '{printf "MARK %s %.3f\n",$2,$3-0.5+t/60}' >> "$O/raw.log"; T=$((T+$(cat "$O/$p.n"))); done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$O/list" -c copy "$O/raw.avi"
