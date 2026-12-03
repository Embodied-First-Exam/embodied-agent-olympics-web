#!/bin/bash
# hero_reclip.sh <clip id> : after replacing a reel clip's source files (assets/media/eo/media/<id>.mp4 and, for HD,
# assets/media/release/full/prev-<id>-1440p.mp4), make its hero still (frame at the span's in-point, browser-decoded),
# its small still and its 720p / HD spans again from site.json hero_playlist. Then rebuild the site.
# Needs a running preview of this worktree (the still is decoded by the browser from the served file).
set -euo pipefail
id="$1"
cd "$(dirname "$0")/.."
base="${PREVIEW:-http://mll-4090-1.cs.northwestern.edu:8042/eo-web-preview-relsite-cl/}"
tin=$(python3 -c "import json,sys; h=[h for h in json.load(open('site.json'))['hero_playlist'] if h['id']==sys.argv[1]][0]; t=float(h['in']); print(f'@{t:g}' if t else '')" "$id")
NODE_PATH=${NODE_PATH:-/data/eo/sportwall1201/tools/node_modules} /data/guichi/tools/node/bin/node tools/hero_posters.js "$base" "$id$tin"
python3 tools/hero_spans.py "$id"
