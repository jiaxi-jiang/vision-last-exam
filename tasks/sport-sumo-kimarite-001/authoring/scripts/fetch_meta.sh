#!/usr/bin/env bash
# Polite sequential metadata fetch (no download, no cookies): id|upload_date|channel_id|title
# Usage: fetch_meta.sh <id_list> <out_file> <scratch_dir>
set -u
cd "$3"
while read -r id; do
  grep -q "^${id}|" "$2" 2>/dev/null && continue
  /opt/anaconda3/bin/yt-dlp --js-runtimes node --no-cookies-from-browser --skip-download --no-write-info-json \
    --socket-timeout 30 --print "%(id)s|%(upload_date)s|%(channel_id)s|%(title)s" \
    "https://www.youtube.com/watch?v=${id}" >> "$2" 2>> "$2.err" || echo "fail $id" >> "$2.err"
  sleep 12
done < "$1"
echo done
