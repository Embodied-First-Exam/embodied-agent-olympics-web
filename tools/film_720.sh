#!/bin/bash
# film_720.sh <film.mp4> [out.mp4] : the film's 720p rung for phones and slow links (VIDPERF N6, 12-03).
# x264 crf 23 capped at 1.6 Mbit/s, AAC 128k, faststart; the 1080p file is left as it is. Re-run on each new cut (v3.8 ...).
# Default output: assets/media/release/film/eo-film-720.mp4 (site.json film.src720; a preview build can point at another
# file with EO_FILM_SRC720).
set -euo pipefail
in="$1"
out="${2:-$(dirname "$0")/../assets/media/release/film/eo-film-720.mp4}"
mkdir -p "$(dirname "$out")"
nice -n 10 ffmpeg -v error -y -i "$in" -vf "scale=1280:-2:flags=lanczos" -c:v libx264 -preset slow -crf 23 \
  -maxrate 1600k -bufsize 3200k -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$out"
ls -la "$out"
