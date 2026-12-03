#!/usr/bin/env bash
# Remove "fallen robot suddenly stands" moments from three site clips (Chi 12-03): frame-accurate re-encode of the
# 720p web file (CRF 26) and the 1440p master (CRF 16), each from its own original (kept in BAK, outside dist).
# Frame ranges are inclusive, 30 fps:
#   badminton_r1107        0-225 + 288-349   ends the side shot before the far robot falls (f228); joins the rally2 cut
#                                           (f288); ends before the near robot falls (f352)          17.67 s -> 9.60 s
#   soccer_hsl_team_r1107  0-350 + 369-474   removes the first 18 frames of the goal view (blue #3 back up, f355-368)
#                                                                                                    15.83 s -> 15.23 s
#   amfootball_r1107       0-320             ends before blue #5's fast get-up (f328) and blue #2's (f358)
#                                                                                                    13.40 s -> 10.70 s
# Usage: BAK=<dir with the original files> tools/popfix_recut.sh
set -euo pipefail
cd "$(dirname "$0")/.."
BAK="${BAK:?set BAK to the folder holding the original clips}"
enc() {  # id  select-expression
  local id=$1 sel=$2
  ffmpeg -v error -y -i "$BAK/prev-$id-1440p.mp4" -vf "select='$sel',setpts=N/30/TB" -an -r 30 -c:v libx264 -profile:v high \
    -preset slow -crf 16 -pix_fmt yuv420p -g 60 -movflags +faststart "assets/media/release/full/prev-$id-1440p.mp4"
  ffmpeg -v error -y -i "$BAK/$id.mp4" -vf "select='$sel',setpts=N/30/TB" -an -r 30 -c:v libx264 -profile:v high \
    -preset slow -crf 26 -pix_fmt yuv420p -g 60 -movflags +faststart "assets/media/eo/media/$id.mp4"
  echo "$id: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "assets/media/eo/media/$id.mp4") s"
}
enc badminton_r1107 "between(n,0,225)+between(n,288,349)"
enc soccer_hsl_team_r1107 "between(n,0,350)+between(n,369,474)"
enc amfootball_r1107 "between(n,0,320)"
