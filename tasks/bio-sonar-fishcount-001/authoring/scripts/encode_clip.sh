#!/usr/bin/env bash
# usage: encode_clip.sh <frames_dir> <W_half> <crf> <out.mp4>
# Crops a 320x560 window centred on the fan boresight (x = W/2) covering half-res rows 500..1059,
# encodes 13.333 fps H.264 (gray content in yuv420p), no audio, no metadata.
set -euo pipefail
fd="$1"; W="$2"; crf="$3"; out="$4"
x0=$(( W / 2 - 160 ))
ffmpeg -nostdin -v error -y -framerate 40/3 -start_number 0 -i "$fd/%04d.jpg" \
  -vf "crop=320:560:${x0}:500,format=gray" -c:v libx264 -preset slow -crf "$crf" \
  -pix_fmt yuv420p -an -sn -dn -map_metadata -1 -map_chapters -1 -bsf:v filter_units=remove_types=6 \
  -fflags +bitexact -flags:v +bitexact -metadata:s:v:0 handler_name= -metadata:s:v:0 language=und "$out"
