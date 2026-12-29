#!/usr/bin/env python3
"""Run tests/test.sh against malformed / adversarial answers for sport-judo-waza-001; each must give
reward 0 with exit 0. Also checks the oracle (gt.json, reward 1), the solution/solve.sh oracle and the
no-answer case.

Usage: python3 test_malformed.py <task_dir> <scratch_dir> [python_bin]
"""
import copy
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

task = Path(sys.argv[1]).resolve()
scratch = Path(sys.argv[2]).resolve()
py = sys.argv[3] if len(sys.argv) > 3 else sys.executable
gt = json.loads((task / "tests/gt.json").read_text())["clips"]
vocab = json.loads((task / "environment/assets/vocabulary.json").read_text())
name_of = {e["code"]: e["name"] for e in vocab}
ids = sorted(gt)
first = ids[0]


def run(writer):
    ws = scratch / "ws"; logs = scratch / "logs"
    shutil.rmtree(ws, ignore_errors=True); shutil.rmtree(logs, ignore_errors=True)
    ws.mkdir(parents=True); logs.mkdir(parents=True)
    writer(ws / "answer.json")
    env = dict(os.environ, VLE_WORKSPACE_DIR=str(ws), VLE_LOG_DIR=str(logs), VLE_PYTHON=py)
    p = subprocess.run(["bash", str(task / "tests/test.sh")], env=env, capture_output=True, text=True)
    rew = (logs / "reward.txt").read_text().strip() if (logs / "reward.txt").exists() else None
    return p.returncode, rew


def wtext(s, enc="utf-8"):
    return lambda p: p.write_bytes(s.encode(enc))


def wobj(o):
    return wtext(json.dumps(o))


def good():
    return copy.deepcopy(gt)


def mut(fn):
    o = good(); fn(o); return wobj(o)


def setv(k, v):
    return mut(lambda o: o.__setitem__(k, v))


def body(o):
    return ",".join(f"\"{k}\":{json.dumps(v)}" for k, v in o.items())


def clip_with(code):
    return next(k for k in ids if gt[k] == code)


def swap_any(o):
    a = ids[0]; b = next(k for k in ids if o[k] != o[a]); o[a], o[b] = o[b], o[a]


def all_majority(o):
    m = Counter(gt.values()).most_common(1)[0][0]
    for k in o:
        o[k] = m


def tok(value):
    return wtext(json.dumps(good()).replace(f"\"{first}\": \"{gt[first]}\"", f"\"{first}\": {value}", 1))


cases = {
    "missing_file": lambda p: None,
    "empty_file": wtext(""),
    "whitespace_only": wtext("  \n"),
    "invalid_json": wtext("{\"c01\": "),
    "trailing_garbage": wtext(json.dumps(good()) + " x"),
    "root_list": wobj([good()]),
    "root_null": wtext("null"),
    "root_string": wtext("\"c01\""),
    "nested_under_clips": wobj({"clips": good()}),
    "gt_file_copy": wobj({"task": "vle/sport-judo-waza-001", "clips": good()}),
    "missing_clip": mut(lambda o: o.pop(ids[5])),
    "extra_clip_c31": mut(lambda o: o.__setitem__("c31", "uchi-mata")),
    "extra_notes_key": mut(lambda o: o.__setitem__("notes", "uchi-mata")),
    "duplicate_key": wtext("{" + body(good()) + f",\"{first}\":\"uchi-mata\"" + "}"),
    "whitespace_colliding_key": wtext("{" + body(good()) + f",\"{first} \":\"uchi-mata\"" + "}"),
    "uppercase_key": mut(lambda o: o.__setitem__(first.upper(), o.pop(first))),
    "unpadded_key": mut(lambda o: o.__setitem__("c1", o.pop("c01"))),
    "array_value": setv(first, [gt[first]]),
    "two_codes_array": setv(first, [gt[first], "uchi-mata"]),
    "null_value": setv(first, None),
    "empty_string": setv(first, ""),
    "object_value": setv(first, {"code": gt[first]}),
    "integer_value": setv(first, 7),
    "bool_value": setv(first, True),
    "capitalised_name_not_code": setv(first, name_of[gt[first]]),
    "uppercase_code": setv(first, gt[first].upper()),
    "padded_code": setv(first, " " + gt[first]),
    "underscore_code": setv(first, gt[first].replace("-", "_")),
    "space_code": setv(first, gt[first].replace("-", " ")),
    "unhyphenated_code": setv(first, gt[first].replace("-", "")),
    "unknown_code_juji_gatame": setv(first, "juji-gatame"),
    "unknown_code_kesa_gatame": setv(first, "kesa-gatame"),
    "unknown_code_seoi": setv(first, "seoi"),
    "nan_token": tok("NaN"),
    "infinity_token": tok("Infinity"),
    "float_token": tok("1.0"),
    "utf16_encoding": wtext(json.dumps(good()), enc="utf-16"),
    "latin1_bytes": lambda p: p.write_bytes(json.dumps(good()).replace(gt[first], "\u00e9", 1).encode("latin-1")),
    "oversize_file": wtext(json.dumps(good()) + " " * 70000),
    "answer_is_directory": lambda p: p.mkdir(),
    "answer_is_symlink": lambda p: (p.parent / "real.json").write_text(json.dumps(good())) or p.symlink_to(p.parent / "real.json"),
    "deep_nesting": wtext("[" * 100000 + "]" * 100000),
    "swap_two_clips": mut(swap_any),
    "all_majority_class": mut(all_majority),
    "one_wrong_last_clip": setv(ids[-1], next(c for c in name_of if c != gt[ids[-1]])),
    # near misses on the confusable pairs
    "o-soto-gari_called_o-uchi-gari": setv(clip_with("o-soto-gari"), "o-uchi-gari"),
    "o-soto-gari_called_o-soto-gaeshi": setv(clip_with("o-soto-gari"), "o-soto-gaeshi"),
    "o-soto-gaeshi_called_o-soto-gari": setv(clip_with("o-soto-gaeshi"), "o-soto-gari"),
    "o-uchi-gari_called_ko-uchi-gari": setv(clip_with("o-uchi-gari"), "ko-uchi-gari"),
    "ko-soto-gari_called_ko-soto-gake": setv(clip_with("ko-soto-gari"), "ko-soto-gake"),
    "uchi-mata_called_harai-goshi": setv(clip_with("uchi-mata"), "harai-goshi"),
    "uchi-mata_called_hane-goshi": setv(clip_with("uchi-mata"), "hane-goshi"),
    "ko-soto-gari_called_o-soto-gari": setv(clip_with("ko-soto-gari"), "o-soto-gari"),
    "uchi-mata-sukashi_called_uchi-mata": setv(clip_with("uchi-mata-sukashi"), "uchi-mata"),
    "seoi-nage_called_ippon-seoi-nage": setv(clip_with("seoi-nage"), "ippon-seoi-nage"),
    "sode-tsurikomi-goshi_called_seoi-nage": setv(clip_with("sode-tsurikomi-goshi"), "seoi-nage"),
    "o-goshi_called_koshi-guruma": setv(clip_with("o-goshi"), "koshi-guruma"),
    "koshi-guruma_called_o-goshi": setv(clip_with("koshi-guruma"), "o-goshi"),
    "tomoe-nage_called_sumi-gaeshi": setv(clip_with("tomoe-nage"), "sumi-gaeshi"),
    "ura-nage_called_tani-otoshi": setv(clip_with("ura-nage"), "tani-otoshi"),
    "tani-otoshi_called_ura-nage": setv(clip_with("tani-otoshi"), "ura-nage"),
    "o-goshi_called_tsuri-goshi": setv(clip_with("o-goshi"), "tsuri-goshi"),
    "ashi-guruma_called_o-guruma": setv(clip_with("ashi-guruma"), "o-guruma"),
    "tai-otoshi_called_seoi-otoshi": setv(clip_with("tai-otoshi"), "seoi-otoshi"),
    "soto-makikomi_called_harai-makikomi": setv(clip_with("soto-makikomi"), "harai-makikomi"),
    "kata-guruma_called_sukui-nage": setv(clip_with("kata-guruma"), "sukui-nage"),
}

fails = 0
for name, w in cases.items():
    code, rew = run(w)
    ok = code == 0 and rew == "0"
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:40s} exit={code} reward={rew}")
code, rew = run(wobj(good()))
ok = code == 0 and rew == "1"
fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'oracle (gt.json)':40s} exit={code} reward={rew}")


def solve_sh(p):
    subprocess.run(["bash", str(task / "solution/solve.sh")], env=dict(os.environ, VLE_WORKSPACE_DIR=str(p.parent)), check=True)


code, rew = run(solve_sh)
ok = code == 0 and rew == "1"
fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'oracle (solution/solve.sh)':40s} exit={code} reward={rew}")
print(f"{len(cases)} adversarial cases; failures: {fails}")
sys.exit(1 if fails else 0)
