#!/usr/bin/env bash
# Download a video-only 1080p (itag 137, H.264) section of a YouTube VOD. No audio stream is fetched.
# Usage: download_section.sh <video_id> <start_sec> <end_sec> <out_dir>
set -euo pipefail
id="$1"; s="$2"; e="$3"; out="$4"
mkdir -p "$out"
/opt/anaconda3/bin/yt-dlp --js-runtimes node -q --no-playlist --no-cookies-from-browser -f 137 \
  --download-sections "*${s}-${e}" -o "${out}/${id}_${s}-${e}.%(ext)s" "https://www.youtube.com/watch?v=${id}"
