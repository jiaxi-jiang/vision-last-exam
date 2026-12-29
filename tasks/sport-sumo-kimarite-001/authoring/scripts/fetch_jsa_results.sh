#!/usr/bin/env bash
# Fetch the Japan Sumo Association's official archived bout results (取組結果) for one basho.
# Usage: fetch_jsa_results.sh <basho_id> <out_dir> [kakuzuke ids...]   (1 makuuchi, 2 juryo, 3 makushita)
# Source page: https://www.sumo.or.jp/ResultRikishiDataDaicho/torikumi/ (POST basho_id, kakuzuke, day)
set -euo pipefail
bid="$1"; out="$2"; shift 2
kakus="${*:-1 2 3}"
mkdir -p "$out"
for k in $kakus; do
  for d in $(seq 1 15); do
    f="$out/jsa_${bid}_k${k}_d${d}.html"
    [ -s "$f" ] && continue
    curl -s -A "Mozilla/5.0" -H "Referer: https://www.sumo.or.jp/ResultRikishiDataDaicho/torikumi/" \
      --data "basho_id=${bid}&kakuzuke=${k}&day=${d}" -o "$f" "https://www.sumo.or.jp/ResultRikishiDataDaicho/torikumi/"
    sleep 1
  done
done
ls "$out" | wc -l
