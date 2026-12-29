#!/usr/bin/env bash
# Download a whole short YouTube video, video-only (no audio stream fetched), 1080p (AV1 399 / VP9 248 / H.264 137),
# no cookies, no account. Each download goes into its own new, empty directory.
# Usage: download_video.sh <video_id> <out_parent_dir>
set -euo pipefail
id="$1"; parent="$2"
out="${parent}/${id}"
if [ -e "$out" ]; then echo "exists: $out" >&2; exit 0; fi
mkdir -p "$out"
/opt/anaconda3/bin/yt-dlp --js-runtimes node -q --no-warnings --no-playlist \
  -f "399/248/137/bv*[height<=1080]" --write-info-json --no-write-comments \
  -o "${out}/${id}.%(ext)s" "https://www.youtube.com/watch?v=${id}"
