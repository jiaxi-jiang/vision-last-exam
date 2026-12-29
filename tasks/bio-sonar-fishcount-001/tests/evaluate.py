#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for bio-sonar-fishcount-001. Standard library only."""
import argparse
import json
import stat
from pathlib import Path

TASK = "vle/bio-sonar-fishcount-001"
KEYS = [f"c{i}" for i in range(1, 8)]
MAX_COUNT = 100000


def unique(items):
    keys = [k for k, _ in items]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate key")
    stripped = [k.strip() if isinstance(k, str) else k for k in keys]
    if len(set(stripped)) != len(stripped):
        raise ValueError("keys collide after whitespace stripping")
    return dict(items)


def reject(token):
    raise ValueError(f"invalid numeric token {token!r}")


def read_answer(p):
    info = p.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > 65536:
        raise ValueError("expected a regular JSON file up to 64 KiB")
    text = p.read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=unique, parse_float=reject, parse_constant=reject)


def validate(obj, name):
    if type(obj) is not dict:
        raise ValueError(f"{name}: root must be a JSON object")
    if set(obj) != set(KEYS) or len(obj) != len(KEYS):
        raise ValueError(f"{name}: expected exactly the keys c1..c7")
    for k in KEYS:
        v = obj[k]
        if type(v) is not int:
            raise ValueError(f"{name}: value for {k} must be a JSON integer")
        if not 0 <= v <= MAX_COUNT:
            raise ValueError(f"{name}: value for {k} out of range")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    truth = json.loads(args.gt.read_text(encoding="utf-8"))["counts"]
    validate(truth, "gt")
    try:
        answer = read_answer(args.pred)
        validate(answer, "answer")
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError) as err:
        report = dict(valid_format=False, error=str(err)[:200], n_exact=0, passed=False)
    else:
        per_clip = {k: answer[k] == truth[k] for k in KEYS}
        n_exact = sum(per_clip.values())
        report = dict(valid_format=True, per_clip_exact=per_clip, n_exact=n_exact,
                      passed=n_exact == len(KEYS))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
