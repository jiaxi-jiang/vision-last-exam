#!/usr/bin/env bash
# Download one JSA YouTube bout video, video-only 1080p H.264 (itag 137): no audio stream is fetched.
# Each download goes into its own new, empty directory: <raw_root>/yt_<id>/
# Usage: download_video.sh <video_id> <raw_root>
set -euo pipefail
id="$1"; root="$2"
out="$root/yt_${id}"
[ -s "$out/${id}.mp4" ] && exit 0
mkdir -p "$out"
/opt/anaconda3/bin/yt-dlp --js-runtimes node -q --no-playlist --no-cookies-from-browser --no-write-info-json \
  -f 137 -o "${out}/${id}.%(ext)s" "https://www.youtube.com/watch?v=${id}"
