#!/usr/bin/env python3
"""Deterministic, strict JSON verifier for sport-judo-waza-001. Standard library only.

reward = 1 iff the answer's key set equals the clip IDs in gt.json exactly and every clip's value is
exactly its ground-truth technique code (case-sensitive string from the 68-code Kodokan nage-waza
vocabulary). Malformed answers of any kind score 0 and the script still exits 0.
"""
import argparse
import json
import re
import stat
from pathlib import Path

TASK = "vle/sport-judo-waza-001"
CODES = frozenset({
    "seoi-nage", "ippon-seoi-nage", "seoi-otoshi", "tai-otoshi", "kata-guruma", "sukui-nage",
    "obi-otoshi", "uki-otoshi", "sumi-otoshi", "yama-arashi", "obi-tori-gaeshi", "morote-gari",
    "kuchiki-taoshi", "kibisu-gaeshi", "uchi-mata-sukashi", "ko-uchi-gaeshi", "uki-goshi", "o-goshi",
    "koshi-guruma", "tsurikomi-goshi", "sode-tsurikomi-goshi", "harai-goshi", "tsuri-goshi", "hane-goshi",
    "utsuri-goshi", "ushiro-goshi", "de-ashi-harai", "hiza-guruma", "sasae-tsurikomi-ashi", "o-soto-gari",
    "o-uchi-gari", "ko-soto-gari", "ko-uchi-gari", "okuri-ashi-harai", "uchi-mata", "ko-soto-gake",
    "ashi-guruma", "harai-tsurikomi-ashi", "o-guruma", "o-soto-guruma", "o-soto-otoshi", "tsubame-gaeshi",
    "o-soto-gaeshi", "o-uchi-gaeshi", "hane-goshi-gaeshi", "harai-goshi-gaeshi", "uchi-mata-gaeshi", "tomoe-nage",
    "sumi-gaeshi", "hikikomi-gaeshi", "tawara-gaeshi", "ura-nage", "yoko-otoshi", "tani-otoshi",
    "hane-makikomi", "soto-makikomi", "uki-waza", "yoko-wakare", "yoko-guruma", "yoko-gake",
    "daki-wakare", "uchi-makikomi", "kani-basami", "o-soto-makikomi", "uchi-mata-makikomi", "harai-makikomi",
    "ko-uchi-makikomi", "kawazu-gake",
})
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
            raise ValueError(f"{cid}: {code[:24]!r} is not an allowed technique code")


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    truth = json.loads(args.gt.read_text(encoding="utf-8"))["clips"]
    assert len(CODES) == 68 and all(v in CODES for v in truth.values()) and all(re.fullmatch(r"c\d\d", k) for k in truth)
    try:
        answer = read_answer(args.pred)
        validate(answer, truth)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError, TypeError) as err:
        report = dict(valid_format=False, error=str(err)[:300], clips_correct=0, n_clips=len(truth), passed=False)
    else:
        ok = sorted(k for k, v in truth.items() if answer[k] == v)
        report = dict(valid_format=True, clips_correct=len(ok), n_clips=len(truth), passed=len(ok) == len(truth))
    report.update(task=TASK, reward=int(report["passed"]))
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(report["reward"]) + "\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
