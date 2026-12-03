#!/usr/bin/env bash
# What we measure clips (home #measure dialog): the four film passages, re-cut from the film's 1920x1080 master.
#   web 720p  -> assets/media/eo/media/measure/<id>.mp4      (+ <id>_poster.jpg, frame 0)
#   HD 1080p  -> assets/media/eo/media/measure/hd/<id>.mp4   (+ hd/<id>_poster.jpg, frame 0)
# Spans are master frames at 25 fps (aligned frame by frame to the v3.8 master, mean error < 1/255):
#   physical     758-1201  (17.76 s)                       ends before the lift
#   competitive  1347-1817 + 1943.5-2357.5, 0.5 s cross-fade   (34.96 s; replaces the dark fly-over, ends before the badminton lift)
#   adaptive     3225-3558 + 1.52 s hold of the last frame (14.88 s; the caption holds in place of the lift-off title)
#   engineering  2529-3145 (24.68 s)
# Picture fades out over the last 0.35 s (frame 0 is the poster); sound fades in and out over 0.35 s. Usage: tools/measure_recut.sh [master.mp4]
set -euo pipefail
cd "$(dirname "$0")/.."
M="${1:-/data/guichi/site_root_8042/promo/film/v3.8_preview/final_master.mp4}"
O=assets/media/eo/media/measure
mkdir -p "$O/hd"
F=0.35
t() { python3 -c "print(f'{$1/25:.4f}')"; }

seg() {  # id  in_frame  out_frame(inclusive)  [hold_s]
  local id=$1 a; a=$(t "$2"); local d; d=$(t "$(( $3 - $2 + 1 ))")
  local hold=${4:-0} total; total=$(python3 -c "print($d+$hold)")
  local fo; fo=$(python3 -c "print(f'{$total-$F:.4f}')")
  local v="trim=start=$a:duration=$d,setpts=PTS-STARTPTS"
  [ "$hold" != 0 ] && v="$v,tpad=stop_mode=clone:stop_duration=$hold"
  v="$v,fade=t=out:st=$fo:d=$F"
  local au="atrim=start=$a:duration=$d,asetpts=PTS-STARTPTS"
  [ "$hold" != 0 ] && au="$au,apad=pad_dur=$hold"
  au="$au,afade=t=in:st=0:d=$F,afade=t=out:st=$fo:d=$F"
  enc "$id" "[0:v]$v[v];[0:a]$au[a]"
}

xcut() {  # id  a_in a_out  b_in b_out  (cross-fade 0.5 s)
  local id=$1 a0 ad b0 bd
  a0=$(t "$2"); ad=$(t "($3 - $2 + 1)"); b0=$(t "$4"); bd=$(t "($5 - $4 + 1)")   # frame numbers may be half frames
  local off total fo; off=$(python3 -c "print(f'{$ad-0.5:.4f}')"); total=$(python3 -c "print($ad+$bd-0.5)")
  fo=$(python3 -c "print(f'{$total-$F:.4f}')")
  enc "$id" "[0:v]trim=start=$a0:duration=$ad,setpts=PTS-STARTPTS[va];[0:v]trim=start=$b0:duration=$bd,setpts=PTS-STARTPTS[vb];\
[va][vb]xfade=transition=fade:duration=0.5:offset=$off,fade=t=out:st=$fo:d=$F[v];\
[0:a]atrim=start=$a0:duration=$ad,asetpts=PTS-STARTPTS[aa];[0:a]atrim=start=$b0:duration=$bd,asetpts=PTS-STARTPTS[ab];\
[aa][ab]acrossfade=d=0.5,afade=t=in:st=0:d=$F,afade=t=out:st=$fo:d=$F[a]"
}

enc() {  # id filtergraph -> HD 1080p and web 720p, posters from frame 0
  local id=$1 g=$2
  ffmpeg -v error -y -i "$M" -filter_complex "$g" -map "[v]" -map "[a]" -r 25 -c:v libx264 -profile:v high -pix_fmt yuv420p \
    -crf 20 -preset slow -g 50 -c:a aac -b:a 128k -movflags +faststart "$O/hd/$id.mp4"
  ffmpeg -v error -y -i "$O/hd/$id.mp4" -vf scale=1280:720:flags=lanczos -c:v libx264 -profile:v high -pix_fmt yuv420p \
    -crf 25 -preset slow -g 50 -c:a aac -b:a 96k -movflags +faststart "$O/$id.mp4"
  ffmpeg -v error -y -i "$O/hd/$id.mp4" -frames:v 1 -q:v 3 "$O/hd/${id}_poster.jpg"
  ffmpeg -v error -y -i "$O/$id.mp4" -frames:v 1 -q:v 4 "$O/${id}_poster.jpg"
  echo "$id: $(du -h "$O/hd/$id.mp4" | cut -f1) HD, $(du -h "$O/$id.mp4" | cut -f1) web"
}

ONLY="${ONLY:-}"
[ -z "$ONLY" ] || [ "$ONLY" = physical ] && seg physical 758 1201
[ -z "$ONLY" ] || [ "$ONLY" = competitive ] && xcut competitive 1347 1817 1943.5 2357.5   # B starts half a frame in, as the earlier cut (874 frames)
[ -z "$ONLY" ] || [ "$ONLY" = adaptive ] && seg adaptive 3225 3558 1.52
[ -z "$ONLY" ] || [ "$ONLY" = engineering ] && seg engineering 2529 3145
