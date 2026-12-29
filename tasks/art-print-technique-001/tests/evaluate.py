#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for art-print-technique-001. Standard library only.

reward = 1 iff every query ID ("q01".."q38") is mapped to its exact ground-truth class
string (one of the eight LABELS below) and the answer's key set equals the query set exactly.
Malformed answers of any kind score 0 and the script still exits 0.
"""
import argparse
import json
import stat
from pathlib import Path

TASK = "vle/art-print-technique-001"
LABELS = frozenset(["engraving", "etching", "drypoint", "mezzotint",
                    "stipple", "lithograph", "woodcut", "wood_engraving"])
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
        raise ValueError("keys must be exactly the query IDs q01..q%02d" % len(truth))
    for iid, lab in obj.items():
        if type(lab) is not str:
            raise ValueError(f"{iid}: label must be a JSON string")
        if lab not in LABELS:
            raise ValueError(f"{iid}: label {lab[:24]!r} not one of the eight class strings")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    truth = json.loads(args.gt.read_text(encoding="utf-8"))["labels"]
    try:
        answer = read_answer(args.pred)
        validate(answer, truth)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError, TypeError) as err:
        report = dict(valid_format=False, error=str(err)[:300], n_correct=0, n_total=len(truth), passed=False)
    else:
        n_correct = sum(1 for k, v in truth.items() if answer[k] == v)
        report = dict(valid_format=True, n_correct=n_correct, n_total=len(truth),
                      accuracy=round(n_correct / len(truth), 4), passed=n_correct == len(truth))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
