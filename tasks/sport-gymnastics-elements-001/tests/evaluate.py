#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for sport-gymnastics-elements-001. Standard library only.

reward = 1 iff the answer's key set equals the 43 clip IDs exactly and every clip's value is exactly
its ground-truth element code (case-sensitive string from the 182-code vocabulary). Malformed answers
of any kind score 0 and the script still exits 0.
"""
import argparse
import json
import re
import stat
from pathlib import Path

TASK = "vle/sport-gymnastics-elements-001"
N_CODES = {"VT": 40, "FX": 35, "BB": 53, "UB": 54}
CODES = frozenset(f"{p}{i:02d}" for p, n in N_CODES.items() for i in range(1, n + 1))
MAX_BYTES = 65536


def unique(items):
    keys = [k for k, _ in items]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate key")
    stripped = [k.strip() for k in keys]
    if len(set(stripped)) != len(stripped):
        raise ValueError("keys collide after whitespace stripping")
    return dict(items)


def reject(token):
    raise ValueError(f"invalid numeric token {token!r}")


def read_answer(p):
    info = p.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("answer must be a regular file")
    if info.st_size == 0 or info.st_size > MAX_BYTES:
        raise ValueError("answer file empty or larger than 64 KiB")
    text = p.read_bytes().decode("utf-8")
    return json.loads(text, object_pairs_hook=unique, parse_float=reject, parse_constant=reject)


def validate(obj, truth):
    if type(obj) is not dict:
        raise ValueError("root must be a JSON object")
    if set(obj) != set(truth) or len(obj) != len(truth):
        raise ValueError("keys must be exactly the %d clip IDs" % len(truth))
    for cid, code in obj.items():
        if type(code) is not str:
            raise ValueError(f"{cid}: value must be a JSON string")
        if code not in CODES:
            raise ValueError(f"{cid}: {code[:12]!r} is not an allowed element code")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    truth = json.loads(args.gt.read_text(encoding="utf-8"))["clips"]
    assert all(v in CODES for v in truth.values()) and all(re.fullmatch(r"c\d\d", k) for k in truth)
    per_app = {p: [0, sum(1 for v in truth.values() if v.startswith(p))] for p in N_CODES}
    try:
        answer = read_answer(args.pred)
        validate(answer, truth)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError, TypeError) as err:
        report = dict(valid_format=False, error=str(err)[:300], clips_correct=0, n_clips=len(truth), passed=False)
    else:
        ok = {k for k, v in truth.items() if answer[k] == v}
        for k in ok:
            per_app[truth[k][:2]][0] += 1
        report = dict(valid_format=True, clips_correct=len(ok), n_clips=len(truth),
                      correct_by_apparatus={p: f"{a}/{b}" for p, (a, b) in per_app.items()},
                      passed=len(ok) == len(truth))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
