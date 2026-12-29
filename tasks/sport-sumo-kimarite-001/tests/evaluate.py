#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for sport-sumo-kimarite-001. Standard library only.

reward = 1 iff the answer's key set equals the bout-ID set exactly and, for every bout, the answer's
kimarite string equals the ground-truth kimarite exactly (case-sensitive, one of the allowed codes).
Malformed answers of any kind score 0 and the script still exits 0.
"""
import argparse
import json
import stat
from pathlib import Path

TASK = "vle/sport-sumo-kimarite-001"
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
    return json.loads(text, object_pairs_hook=unique, parse_int=reject, parse_float=reject,
                      parse_constant=reject)


def validate(obj, truth, codes):
    if type(obj) is not dict:
        raise ValueError("root must be a JSON object")
    if set(obj) != set(truth) or len(obj) != len(truth):
        raise ValueError("keys must be exactly the %d bout IDs" % len(truth))
    for bid, val in obj.items():
        if type(val) is not str:
            raise ValueError(f"{bid}: value must be a JSON string")
        if val not in codes:
            raise ValueError(f"{bid}: {val[:24]!r} is not an allowed kimarite code")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    gt = json.loads(args.gt.read_text(encoding="utf-8"))
    truth, codes = gt["bouts"], frozenset(gt["allowed_codes"])
    try:
        answer = read_answer(args.pred)
        validate(answer, truth, codes)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError, TypeError) as err:
        report = dict(valid_format=False, error=str(err)[:300], bouts_correct=0, n_bouts=len(truth), passed=False)
    else:
        ok = sum(1 for k, v in truth.items() if answer[k] == v)
        report = dict(valid_format=True, bouts_correct=ok, n_bouts=len(truth), passed=ok == len(truth))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
