#!/usr/bin/env python3
"""Cross-check JSA official kimarite against the sumodb.sumogames.de mirror (fan database; cross-check only).

Usage: python -I crosscheck_sumodb.py <sumodb_html_dir> <basho yyyymm> <jsa_rows.json> <out.json>
Parses Results.aspx?b=<basho>&d=<day> pages (Makuuchi, Juryo and any further divisions present), matches
bouts to JSA rows by day and the two shikona (kanji, from sumodb's title attributes) and compares the
kimarite (JSA Japanese name mapped to sumodb's romanisation) and the winner.
"""
import html
import json
import re
import sys
from pathlib import Path

JP2EN = {"寄り切り": "yorikiri", "寄り倒し": "yoritaoshi", "押し出し": "oshidashi", "押し倒し": "oshitaoshi",
         "突き出し": "tsukidashi", "突き倒し": "tsukitaoshi", "送り出し": "okuridashi", "叩き込み": "hatakikomi",
         "引き落とし": "hikiotoshi", "突き落とし": "tsukiotoshi", "肩透かし": "katasukashi", "上手投げ": "uwatenage",
         "下手投げ": "shitatenage", "小手投げ": "kotenage", "掬い投げ": "sukuinage", "上手出し投げ": "uwatedashinage",
         "下手出し投げ": "shitatedashinage", "首投げ": "kubinage", "極め出し": "kimedashi", "送り倒し": "okuritaoshi",
         "外掛け": "sotogake", "内掛け": "uchigake", "とったり": "tottari", "渡し込み": "watashikomi",
         "内無双": "uchimuso", "上手捻り": "uwatehineri", "下手捻り": "shitatehineri", "送り投げ": "okurinage",
         "引っ掛け": "hikkake", "掛け投げ": "kakenage", "うっちゃり": "utchari", "切り返し": "kirikaeshi",
         "浴せ倒し": "abisetaoshi", "浴びせ倒し": "abisetaoshi", "つき手": "tsukite", "踏み出し": "fumidashi",
         "勇み足": "isamiashi", "足取り": "ashitori", "不戦": "fusen", "反則": "hansoku"}


def norm(s):
    return s.replace("髙", "高").strip()


def parse(path):
    t = path.read_text(encoding="utf-8", errors="replace")
    day = int(re.search(r"d=(\d+)|_(\d+)\.html$", path.name).group(2))
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", t, re.S):
        if "tk_kim" not in tr:
            continue
        kek = re.findall(r'class="tk_kekka"><img src="img/hoshi_(\w+)\.gif', tr)
        e = re.search(r'class="tk_east">.*?title=\'([^,\']+)', tr, re.S)
        w = re.search(r'class="tk_west">.*?title=\'([^,\']+)', tr, re.S)
        k = re.search(r'class="tk_kim"><font size="1">.*?</font>(.*?)<br', tr, re.S)
        if not (e and w and k):
            continue
        out.append(dict(day=day, east=norm(html.unescape(e.group(1))), west=norm(html.unescape(w.group(1))),
                        kimarite=re.sub(r"<[^>]+>", "", k.group(1)).strip(), kekka=kek))
    return out


def main():
    d, basho, jsa_f, out_f = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    rows = []
    for p in sorted(d.glob(f"r_{basho}_*.html")):
        rows += parse(p)
    jsa = json.loads(Path(jsa_f).read_text(encoding="utf-8"))
    idx = {(r["day"], r["east"], r["west"]): r for r in rows}
    res, agree, disagree, missing = [], 0, [], 0
    for j in jsa:
        if j["playoff"] or not j["east"]["shikona"]:
            continue
        key = (j["day"], norm(j["east"]["shikona"]), norm(j["west"]["shikona"]))
        s = idx.get(key)
        if not s:
            missing += 1
            continue
        en = JP2EN.get(j["kimarite"], "?" + j["kimarite"])
        sw = "east" if s["kekka"] and s["kekka"][0] in ("shiro", "fusensho") else "west"
        ok = (en == s["kimarite"]) and (sw == j["winner"])
        agree += ok
        if not ok:
            disagree.append(dict(day=j["day"], east=key[1], west=key[2], jsa=j["kimarite"], jsa_en=en,
                                 sumodb=s["kimarite"], jsa_winner=j["winner"], sumodb_winner=sw))
        res.append(dict(day=j["day"], kakuzuke=j["kakuzuke"], east=key[1], west=key[2], jsa=j["kimarite"],
                        sumodb=s["kimarite"], agree=ok))
    summary = dict(sumodb_rows=len(rows), matched=len(res), agree=agree, disagree=disagree, jsa_rows_unmatched=missing)
    Path(out_f).write_text(json.dumps(dict(summary=summary, rows=res), ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
