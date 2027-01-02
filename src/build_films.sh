#!/usr/bin/env bash
# Renders both films into docs/videos. Needs ffmpeg, the packages in requirements.txt,
# the Inter font (INTER_DIR) and Latin Modern Math (MATH_FONT). See README.md.
set -euo pipefail
cd "$(dirname "$0")"
OUT=../docs/videos
mkdir -p out sci/out "$OUT"
join() { # folder, output name, crf, scenes...
  local dir=$1 name=$2 crf=$3; shift 3
  : > "$dir/list.txt"; for s in "$@"; do echo "file '$s.mp4'" >> "$dir/list.txt"; done
  ffmpeg -y -loglevel error -f concat -i "$dir/list.txt" -i "$dir/a.wav" -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf "$crf" -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart -shortest "$OUT/$name.mp4"
}
G=(title cg cap cop chase delay step split age help end)
S=(title pend ruler force grow xi deriv ankle tau zoom parts lock pull muscle why step split map risk help end)
python3 film_general.py "${G[@]}"; python3 soundtrack_general.py; join out the-race-to-stay-upright 20 "${G[@]}"
python3 film_science.py "${S[@]}"; python3 soundtrack_science.py; join sci/out the-physics-of-staying-upright 23 "${S[@]}"
