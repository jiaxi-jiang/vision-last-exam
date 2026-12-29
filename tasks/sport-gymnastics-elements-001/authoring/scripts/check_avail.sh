#!/usr/bin/env bash
# Print availability/metadata for one YouTube ID (no download, no cookies).
id="$1"
out=$(/opt/anaconda3/bin/yt-dlp --js-runtimes node --skip-download --no-warnings \
  --print "%(id)s	%(duration)s	%(height)s	%(fps)s	%(upload_date)s	%(channel)s	%(license)s	%(title)s" \
  "https://www.youtube.com/watch?v=${id}" 2>/dev/null) && echo "$out" || echo "${id}	DEAD"
