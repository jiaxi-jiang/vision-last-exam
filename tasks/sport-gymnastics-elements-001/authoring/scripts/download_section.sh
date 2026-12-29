#!/usr/bin/env bash
# Download a video-only section (best H.264 <=1080p) of a YouTube video. No audio stream is fetched,
# no cookies, no account. Usage: download_section.sh <video_id> <start_sec> <end_sec> <out_dir> [height]
set -euo pipefail
id="$1"; s="$2"; e="$3"; out="$4"; h="${5:-1080}"
mkdir -p "$out"
/opt/anaconda3/bin/yt-dlp --js-runtimes node -q --no-warnings --no-playlist \
  -f "bv*[height<=${h}][vcodec^=avc1]/bv*[height<=${h}]" \
  --download-sections "*${s}-${e}" -o "${out}/${id}_${s}-${e}.%(ext)s" "https://www.youtube.com/watch?v=${id}"
