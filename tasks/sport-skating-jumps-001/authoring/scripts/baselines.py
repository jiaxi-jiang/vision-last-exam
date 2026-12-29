#!/usr/bin/env python3
"""Prior baselines for sport-skating-jumps-001, computed from the parsed 2026/27 Grand Prix FS protocols.

Usage: python -I baselines.py <protocols.json> <task_gt.json> <selection.json> <out.json>

selection.json maps each program ID (p1..) to {"event_key": "gpfin2026_W", "name": "...", "discipline": "W"|"M"}.
The selected programs are excluded from the reference corpus (leave-them-out).

Baselines (each predicts every element without looking at the video, except B, which is given the
true number of jumps in each element, as visible in the clip):
  A  slot prior: for element slot k, the most frequent complete element (jump list) at slot k in the
     same discipline's corpus.
  A2 modal-layout prior: the single most frequent complete six-element layout of the discipline.
  B  count-aware prior: for slot k and the true jump count n, the most frequent element with n jumps at
     slot k (falling back to any slot) in the discipline's corpus.
  C  rotation-oracle + type prior (diagnostic, not a solver): the true rotation count of every jump is
     given; the type is the corpus mode for (discipline, rotation, position in element, element length),
     falling back to (discipline, rotation).
  D  type-oracle + rotation prior (diagnostic): the true type of every jump is given; the rotation count
     is the corpus mode for (discipline, type, position in element, element length), falling back to
     (discipline, type).
Scores: elements exactly right, jumps right at the same position (only when length matches), all-correct.
"""
import json
import sys
from collections import Counter


def norm(el):
    return ["1Eu" if j["type"] == "Eu" else f"{j['rot']}{j['type']}" for j in el["jumps"]]


def score(pred, gt):
    el = sum(pred[k] == v for k, v in gt.items())
    jp = sum(sum(a == b for a, b in zip(pred[k], v)) for k, v in gt.items() if len(pred[k]) == len(v))
    return dict(elements_correct=el, n_elements=len(gt), jumps_correct=jp,
                n_jumps=sum(len(v) for v in gt.values()), all_correct=int(el == len(gt)))


def main():
    prot = json.load(open(sys.argv[1]))
    gt = json.load(open(sys.argv[2]))["elements"]
    sel = json.load(open(sys.argv[3]))
    excl = {(v["event_key"], v["name"]) for v in sel.values()}
    corpus = {"M": [], "W": []}
    for key, sk in prot.items():
        disc = key.split("_")[1]
        for s in sk:
            if (key, s["name"]) in excl:
                continue
            corpus[disc].append([norm(e) for e in s["jump_elements"]])
    slot_mode, layout_mode, cnt_mode, any_cnt_mode = {}, {}, {}, {}
    for d, progs in corpus.items():
        L = max(len(p) for p in progs)
        slot_mode[d] = [Counter(tuple(p[k]) for p in progs if len(p) > k).most_common(1)[0][0] for k in range(L)]
        layout_mode[d] = Counter(tuple(tuple(e) for e in p) for p in progs).most_common(1)[0]
        for k in range(L):
            for n in range(1, 7):
                c = Counter(tuple(p[k]) for p in progs if len(p) > k and len(p[k]) == n)
                if c:
                    cnt_mode[(d, k, n)] = c.most_common(1)[0][0]
        for n in range(1, 7):
            c = Counter(tuple(e) for p in progs for e in p if len(e) == n)
            if c:
                any_cnt_mode[(d, n)] = c.most_common(1)[0][0]
    split = lambda c: ("1", "Eu") if c == "1Eu" else (c[0], c[1:])
    type_given_rot, rot_given_type = Counter(), Counter()
    for d, progs in corpus.items():
        for p in progs:
            for e in p:
                for i, c in enumerate(e):
                    r, t = split(c)
                    for key in ((d, r, i, len(e)), (d, r)):
                        type_given_rot[(key, t)] += 1
                    for key in ((d, t, i, len(e)), (d, t)):
                        rot_given_type[(key, r)] += 1

    def mode(counter, keys):
        for key in keys:
            c = {v: n for (k, v), n in counter.items() if k == key}
            if c:
                return max(sorted(c), key=c.get)
        return None

    preds = {"A_slot_prior": {}, "A2_modal_layout": {}, "B_count_aware_prior": {},
             "C_rotation_oracle_type_prior": {}, "D_type_oracle_rotation_prior": {}}
    for cid, v in gt.items():
        pid, e = cid.split("_")
        k = int(e[1:]) - 1
        d = sel[pid]["discipline"]
        preds["A_slot_prior"][cid] = list(slot_mode[d][k]) if k < len(slot_mode[d]) else ["3Lz"]
        lay = layout_mode[d][0]
        preds["A2_modal_layout"][cid] = list(lay[k]) if k < len(lay) else ["3Lz"]
        n = len(v)
        preds["B_count_aware_prior"][cid] = list(cnt_mode.get((d, k, n), any_cnt_mode.get((d, n), ("3Lz",) * n)))
        c_pred, d_pred = [], []
        for i, code in enumerate(v):
            r, t = split(code)
            tt = mode(type_given_rot, [(d, r, i, n), (d, r)]) or "T"
            rr = mode(rot_given_type, [(d, t, i, n), (d, t)]) or "3"
            c_pred.append("1Eu" if tt == "Eu" else r + tt)
            d_pred.append("1Eu" if t == "Eu" else rr + t)
        preds["C_rotation_oracle_type_prior"][cid] = c_pred
        preds["D_type_oracle_rotation_prior"][cid] = d_pred
    out = {"corpus_programs": {d: len(p) for d, p in corpus.items()},
           "slot_mode": {d: [list(x) for x in v] for d, v in slot_mode.items()},
           "modal_layout": {d: {"layout": [list(x) for x in v[0]], "count": v[1]} for d, v in layout_mode.items()},
           "scores": {name: score(p, gt) for name, p in preds.items()},
           "predictions": preds}
    json.dump(out, open(sys.argv[4], "w"), indent=1)
    for name, s in out["scores"].items():
        print(name, s)
    print("modal layouts:", {d: v for d, v in out["modal_layout"].items()})


if __name__ == "__main__":
    main()
