#!/usr/bin/env bash
# Polite sequential downloader: one video at a time, pause between downloads; when YouTube refuses,
# wait 10 minutes before trying again. Usage: slow_download_loop.sh <id_list> <raw_root> <max_hours>
set -uo pipefail
list="$1"; root="$2"; maxh="$3"
end=$(( $(date +%s) + maxh*3600 ))
here="$(cd "$(dirname "$0")" && pwd)"
while [ "$(date +%s)" -lt "$end" ]; do
  pending=0
  for id in $(cat "$list"); do
    [ -s "$root/yt_${id}/${id}.mp4" ] && continue
    pending=1
    if "$here/download_video.sh" "$id" "$root" >/dev/null 2>"$root/../work/dl_last_err.txt"; then
      echo "$(date +%H:%M:%S) ok $id"; sleep 75
    else
      if grep -q "not available" "$root/../work/dl_last_err.txt"; then echo "$(date +%H:%M:%S) unavailable $id"; echo "$id" >> "$root/../work/dl_unavailable.txt"; sed -i '' "/^${id}$/d" "$list"; continue; fi
      echo "$(date +%H:%M:%S) blocked at $id; waiting 900 s"; rmdir "$root/yt_${id}" 2>/dev/null; sleep 900; break
    fi
  done
  [ "$pending" -eq 0 ] && { echo "all done"; break; }
done
