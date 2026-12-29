#!/usr/bin/env bash
# rv.sh <id> <A0> <A1> <B0> <B1> [fstep=4] [crop=0.05,0.1,0.95,0.95] [tileB=400] [colsB=6]
cd "${SUMO_ROOT:-.}"  # project root with data_raw/, work/, scripts/
/opt/anaconda3/bin/python -I scripts/review_sheet.py data_raw/yt_$1/$1.mp4 work/review/$1.jpg $2 $3 $4 $5 0.5 ${6:-4} ${7:-0.05,0.1,0.95,0.95} 120 ${8:-400} ${9:-6}
