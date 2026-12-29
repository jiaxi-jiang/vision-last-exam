#!/usr/bin/env python3
"""Pick candidate FineGym segments per target gym288 class from preferred source videos.

Usage: python -I pick_candidates.py <segments.json> <out.json> <per_class>
Preference: genuine 60 fps sources first, then official-channel 1080p sources; at most one
candidate per (class, video); at most MAX_PER_VIDEO candidates per video overall.
"""
import json
import random
import sys

TIER_A = ["26Y8BsNiiL8", "k8zhOvRBjGo", "A0xAXXysHUo", "4mzbybgzoJo", "yj0pNXcTK0k"]
TIER_B = ["mQ59PLtU4QA", "VWsVUnoyUoA", "X4CY5MZwI9I", "ICL5k84viw0", "Ny0ZMOIyb9M", "gDmmqalpisc", "mgtMKd072Pg",
          "2AGztyrY25g", "BQhX6F3gpp8", "GF8D7Dx2mhs", "nEoD3t5O3Hg", "EizeIkrDtQk", "AZ4wWG6Rcak", "YesOPAkCA40",
          "nSDRagdrJ-A", "TXpgPT5Jdiw", "P31Ht3H76ok", "cWztehyIFkg", "IP96HTdCvWs", "eH-ZgOT8ASM", "Gng3ezTNGog",
          "l-ctNiOuCBc", "MDxIRDDWw1w"]
TARGETS = [15, 11, 12, 10, 14, 1, 0, 30, 32, 27, 19, 18,
           122, 117, 121, 116, 126, 129, 115, 125, 124, 128, 107, 106, 98, 102,
           215, 219, 221, 224, 220, 184, 186, 191, 196, 188, 193, 194, 181, 180, 170, 177,
           276, 285, 284, 278, 282, 233, 234, 239, 240, 256, 263, 264, 266, 267]
MAX_PER_VIDEO = 7

rows = json.load(open(sys.argv[1]))
per = int(sys.argv[3])
rng = random.Random(7)
use = {}
out = []
for c in TARGETS:
    got = 0
    for tier in (TIER_A, TIER_B):
        vids = tier[:]
        rng.shuffle(vids)
        for v in vids:
            if got >= per:
                break
            if use.get(v, 0) >= MAX_PER_VIDEO:
                continue
            cand = [r for r in rows if r["vid"] == v and r["clabel"] == c]
            if not cand:
                continue
            r = rng.choice(cand)
            use[v] = use.get(v, 0) + 1
            got += 1
            out.append(r)
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out), "candidates;", use)
