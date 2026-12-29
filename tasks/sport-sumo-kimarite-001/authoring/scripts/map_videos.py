#!/usr/bin/env python3
"""Map JSA YouTube bout-video titles to official JSA result rows.

Usage: python -I map_videos.py <videos.txt id|title|duration> <jsa.json> <basho_tag e.g. 九州場所> <out.json>
"""
import json
import re
import sys
import unicodedata

DAYS = {"初日": 1, "中日": 8, "千秋楽": 15, "二日目": 2, "三日目": 3}


def norm(s):
    return unicodedata.normalize("NFKC", s).replace("髙", "高")


def main():
    vids = []
    for l in open(sys.argv[1], encoding="utf-8"):
        if l.strip():
            p = l.rstrip("\n").split("|")
            vids.append((p[0], "|".join(p[1:-1]), p[-1] if p[-1].isdigit() else "0"))
    rows = json.load(open(sys.argv[2], encoding="utf-8"))
    tag = sys.argv[3]
    out = []
    for vid, title, dur in vids:
        t = norm(title)
        if tag not in t or not t.startswith("大相撲"):
            continue
        m = re.search(r"大相撲\s+(.+?)[-－ー―‐−](.+?)<令和\s*[0-9]+年" + tag + r"・(.+?)>", t)
        if not m:
            out.append(dict(id=vid, title=title, dur=int(dur), status="unparsed"))
            continue
        a, b, dstr = m.groups()
        if "上位五番" in t:
            out.append(dict(id=vid, title=title, dur=int(dur), status="makushita5"))
            continue
        if "決定戦" in dstr:
            day, playoff = 15, True
        else:
            playoff = False
            day = DAYS.get(dstr) or int(re.sub(r"\D", "", dstr))

        def clean(x):
            x = re.sub(r"\(.*?\)", "", x)
            x = re.sub(r"^(横綱|大関|関脇|小結)\s*", "", x.strip())
            return x.strip()
        e, w = clean(a), clean(b)
        hits = [r for r in rows if r["day"] == day and r["playoff"] == playoff and
                {r["east"]["shikona"], r["west"]["shikona"]} == {e, w}]
        day_mismatch = False
        if not hits and not playoff:
            hits = [r for r in rows if not r["playoff"] and {r["east"]["shikona"], r["west"]["shikona"]} == {e, w}]
            day_mismatch = True
        if len(hits) != 1:
            out.append(dict(id=vid, title=title, dur=int(dur), status=f"nomatch{len(hits)}", e=e, w=w, day=day))
            continue
        r = hits[0]
        win = r[r["winner"]]["shikona"] if r["winner"] else None
        los = r["west" if r["winner"] == "east" else "east"]["shikona"] if r["winner"] else None
        out.append(dict(id=vid, title=title, dur=int(dur), status="ok", day=hits[0]["day"], title_day=day, day_mismatch=day_mismatch, playoff=playoff, kakuzuke=r["kakuzuke"],
                        east=r["east"]["shikona"], west=r["west"]["shikona"], winner=win, loser=los,
                        kimarite=r["kimarite"], technic_id=r["technic_id"], title_order_east_first=(e == r["east"]["shikona"])))
    json.dump(out, open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    print(Counter(o["status"] for o in out))
    print(Counter(o.get("kimarite") for o in out if o["status"] == "ok").most_common())
    for o in out:
        if o["status"] not in ("ok", "makushita5"):
            print(o)


if __name__ == "__main__":
    main()
