#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for sport-skating-jumps-001. Standard library only.

reward = 1 iff the answer's key set equals the clip-ID set exactly and, for every clip, the
answer's array of jump codes equals the ground-truth array exactly (same length, same order,
same case-sensitive codes). Malformed answers of any kind score 0 and the script still exits 0.
"""
import argparse
import json
import stat
from pathlib import Path

TASK = "vle/sport-skating-jumps-001"
CODES = frozenset([f"{r}{t}" for r in (1, 2, 3, 4) for t in ("T", "S", "Lo", "F", "Lz", "A")] + ["1Eu"])
MAX_JUMPS = 6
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
    for cid, seq in obj.items():
        if type(seq) is not list or not 1 <= len(seq) <= MAX_JUMPS:
            raise ValueError(f"{cid}: value must be a JSON array of 1..{MAX_JUMPS} jump codes")
        for code in seq:
            if type(code) is not str:
                raise ValueError(f"{cid}: every jump code must be a JSON string")
            if code not in CODES:
                raise ValueError(f"{cid}: {code[:12]!r} is not an allowed jump code")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    truth = json.loads(args.gt.read_text(encoding="utf-8"))["elements"]
    n_jumps = sum(len(v) for v in truth.values())
    try:
        answer = read_answer(args.pred)
        validate(answer, truth)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError, TypeError) as err:
        report = dict(valid_format=False, error=str(err)[:300], elements_correct=0, n_elements=len(truth),
                      jumps_correct=0, n_jumps=n_jumps, passed=False)
    else:
        el_ok = sum(1 for k, v in truth.items() if answer[k] == v)
        jp_ok = sum(sum(1 for a, b in zip(answer[k], v) if a == b) for k, v in truth.items()
                    if len(answer[k]) == len(v))
        report = dict(valid_format=True, elements_correct=el_ok, n_elements=len(truth), jumps_correct=jp_ok,
                      n_jumps=n_jumps, passed=el_ok == len(truth))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
