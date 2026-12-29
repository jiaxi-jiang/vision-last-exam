#!/usr/bin/env python3
"""Print day / east / west / winner / kimarite for video ids. Usage: python -I info.py <map.json> <id>..."""
import json
import sys
m = {x["id"]: x for x in json.load(open(sys.argv[1])) if x.get("status") == "ok"}
for i in sys.argv[2:]:
    x = m.get(i)
    if not x:
        print(i, "not found")
        continue
    side = "east(L at tachiai)" if x["winner"] == x["east"] else "west(R at tachiai)"
    print(f'{i} d{x["day"]} k{x["kakuzuke"]} {x["east"]}(E) vs {x["west"]}(W) -> {x["winner"]} {side} {x["kimarite"]}')
