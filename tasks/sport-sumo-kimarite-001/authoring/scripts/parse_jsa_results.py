#!/usr/bin/env python3
"""Parse JSA archived torikumi pages (fetch_jsa_results.sh) into JSON rows.

Usage: python -I parse_jsa_results.py <html_dir> <out.json>
Each row: basho_id, kakuzuke, day, idx (order within the page), east/west {rank, shikona, rikishi_id,
record, result}, kimarite (Japanese, as printed), technic_id, winner ('east'|'west'|None), playoff flag.
"""
import html
import json
import re
import sys
from pathlib import Path

CELL = re.compile(r'<td class="(?P<cls>[^"]*)"[^>]*>(?P<body>.*?)</td>\s*(?=<td|</tr>)', re.S)


def player(body):
    rank = re.search(r'<span class="rank">([^<]*)</span>', body)
    name = re.search(r'profile/(\d+)/">\s*<span[^>]*>([^<]*)</span>', body)
    perf = re.search(r'<span class="perform">([^<]*)</span>', body)
    return dict(rank=html.unescape(rank.group(1)).strip() if rank else None,
                rikishi_id=int(name.group(1)) if name else None,
                shikona=html.unescape(name.group(2)).strip() if name else None,
                record=html.unescape(perf.group(1)).strip() if perf else None)


def parse(path):
    t = path.read_text(encoding="utf-8")
    m = re.search(r'jsa_(\d+)_k(\d+)_d(\d+)', path.name)
    bid, kaku, day = map(int, m.groups())
    rows = []
    # split main table vs playoff table
    parts = re.split(r'優勝決定戦', t, maxsplit=1)
    for pi, part in enumerate(parts):
        for tr in re.findall(r'<tr>(.*?)</tr>', part, re.S):
            if 'class="decide"' not in tr:
                continue
            tds = re.findall(r'<td class="([^"]*)"[^>]*>(.*?)</td>', tr, re.S)
            if len(tds) < 5:
                continue
            (c0, b0), (c1, b1), (c2, b2), (c3, b3), (c4, b4) = tds[:5]
            kim = re.sub(r'<[^>]+>', '', b2)
            kim = html.unescape(kim).replace('\xa0', ' ').strip()
            tid = re.search(r'getTechnic\((\d+)\)', b2)
            e, w = player(b0), player(b4)
            e['result'] = re.search(r'alt="([^"]*)"', b1).group(1) if 'alt=' in b1 else None
            w['result'] = re.search(r'alt="([^"]*)"', b3).group(1) if 'alt=' in b3 else None
            win = 'east' if e['result'] in ('白丸', '不戦勝') else ('west' if w['result'] in ('白丸', '不戦勝') else None)
            rows.append(dict(basho_id=bid, kakuzuke=kaku, day=day, playoff=bool(pi), idx=len(rows),
                             east=e, west=w, kimarite=kim, technic_id=int(tid.group(1)) if tid else None,
                             winner=win))
    return rows


def main():
    d, out = Path(sys.argv[1]), Path(sys.argv[2])
    allrows = []
    for p in sorted(d.glob('jsa_*_k*_d*.html'), key=lambda p: tuple(map(int, re.findall(r'\d+', p.name)))):
        allrows += parse(p)
    out.write_text(json.dumps(allrows, ensure_ascii=False, indent=0))
    from collections import Counter
    print(len(allrows), 'rows')
    for k in (1, 2, 3):
        c = Counter(r['kimarite'] for r in allrows if r['kakuzuke'] == k)
        print(k, sum(c.values()), c.most_common())


if __name__ == '__main__':
    main()
