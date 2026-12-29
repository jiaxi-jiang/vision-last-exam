#!/usr/bin/env python3
"""Fetch official IJF contest data (scores + technique tags) from the public judobase API (data.ijf.org), no account.

Usage: python -I fetch_judobase.py <out_dir> <id_competition> [<id_competition> ...]
Writes <out_dir>/comp_<id>.json: the raw API response of
  https://data.ijf.org/api/get_json?params[action]=contest.find&params[id_competition]=<id>&params[id_weight]=0
      &params[order_by]=cnum&params[limit]=0&params[part]=info,score_list,events
"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://data.ijf.org/api/get_json"


def url_for(cid):
    q = {"params[action]": "contest.find", "params[id_competition]": str(cid), "params[id_weight]": "0",
         "params[order_by]": "cnum", "params[limit]": "0", "params[part]": "info,score_list,events"}
    return BASE + "?" + urllib.parse.urlencode(q)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for cid in sys.argv[2:]:
        dst = out / f"comp_{cid}.json"
        if dst.exists() and dst.stat().st_size > 1000:
            continue
        req = urllib.request.Request(url_for(cid), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
        dst.write_bytes(data)
        print(cid, len(data), flush=True)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
