#!/usr/bin/env bash
# Overview sheets (one tile every <step> s, <w>-px tiles) for every downloaded video that has none yet.
# Usage: make_overviews.sh <raw_root> <out_dir> [step=2] [w=112] [cols=20]
set -uo pipefail
root="$1"; out="$2"; step="${3:-2}"; w="${4:-112}"; cols="${5:-20}"; here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"
for d in "$root"/yt_*/; do
  id=$(basename "$d"); id=${id#yt_}; f="$d$id.mp4"
  [ -s "$f" ] || continue
  [ -s "$out/$id.jpg" ] && continue
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  /opt/anaconda3/bin/python -I "$here/contact_sheet.py" "$f" "$out/$id.jpg" 0 "$dur" "$step" "$cols" "$w" >/dev/null && echo "$id"
done
