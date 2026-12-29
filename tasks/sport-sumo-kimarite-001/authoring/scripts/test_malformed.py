#!/usr/bin/env python3
"""Run tests/test.sh against malformed / adversarial answers for sport-sumo-kimarite-001; each must give
reward 0 with exit 0. Also checks the oracle (reward 1), the solution/solve.sh oracle, and no answer.

Usage: python3 test_malformed.py <task_dir> <scratch_dir> [python_bin]
"""
import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
scratch = Path(sys.argv[2]).resolve()
py = sys.argv[3] if len(sys.argv) > 3 else sys.executable
G = json.loads((task / "tests/gt.json").read_text(encoding="utf-8"))
gt, codes = G["bouts"], G["allowed_codes"]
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
    return wtext(json.dumps(o, ensure_ascii=False))


def good():
    return copy.deepcopy(gt)


def mut(fn):
    o = good(); fn(o); return wobj(o)


def body(o):
    return ",".join(f"\"{k}\":{json.dumps(v)}" for k, v in o.items())


def setv(k, v):
    return mut(lambda o: o.__setitem__(k, v))


def first_with(code):
    return next((k for k in ids if gt[k] == code), None)


def replace_class(a, b):
    """Every bout whose truth is `a` answered `b` (only if `a` occurs)."""
    def f(o):
        for k in o:
            if o[k] == a:
                o[k] = b
    return f


def swap_two(o):
    a = ids[0]; b = next(k for k in ids if o[k] != o[a]); o[a], o[b] = o[b], o[a]


def all_same(c):
    return lambda o: o.update({k: c for k in o})


JP = {"yorikiri": "寄り切り", "oshidashi": "押し出し"}
cases = {
    "missing_file": lambda p: None,
    "empty_file": wtext(""),
    "whitespace_only": wtext("  \n"),
    "invalid_json": wtext("{\"" + first + "\": "),
    "root_list": wobj([good()]),
    "root_null": wtext("null"),
    "root_string": wtext("\"" + first + "\""),
    "nested_under_bouts": wobj({"bouts": good()}),
    "missing_bout": mut(lambda o: o.pop(ids[3])),
    "extra_bout": mut(lambda o: o.__setitem__("b99", "yorikiri")),
    "extra_notes_key": mut(lambda o: o.__setitem__("notes", "yorikiri")),
    "duplicate_key": wtext("{" + body(good()) + f",\"{first}\":\"yorikiri\"" + "}"),
    "whitespace_colliding_key": wtext("{" + body(good()) + f",\"{first} \":\"yorikiri\"" + "}"),
    "uppercase_key": mut(lambda o: o.__setitem__(first.upper(), o.pop(first))),
    "unpadded_key": mut(lambda o: o.__setitem__(first.replace("b0", "b"), o.pop(first))),
    "array_value": setv(first, [gt[first]]),
    "null_value": setv(first, None),
    "integer_value": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": 1", 1)),
    "float_value": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": 1.0", 1)),
    "nan_token": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": NaN", 1)),
    "infinity_token": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": Infinity", 1)),
    "object_value": setv(first, {"kimarite": gt[first]}),
    "bool_value": setv(first, True),
    "uppercase_code": setv(first, gt[first].upper()),
    "capitalised_code": setv(first, gt[first].capitalize()),
    "padded_code": setv(first, " " + gt[first]),
    "hyphenated_code": setv(first, gt[first][:3] + "-" + gt[first][3:]),
    "japanese_code": setv(first, "寄り切り"),
    "unknown_code_tsukidashi": setv(first, "tsukidashi"),
    "unknown_code_abisetaoshi": setv(first, "abisetaoshi"),
    "unknown_code_tsukiotoshi": setv(first, "tsukiotoshi"),
    "empty_string": setv(first, ""),
    "utf16_encoding": wtext(json.dumps(good()), enc="utf-16"),
    "utf8_bom": lambda p: p.write_bytes(b"\xef\xbb\xbf" + json.dumps(good()).encode()),
    "oversize_file": wtext(json.dumps(good()) + " " * 70000),
    "answer_is_directory": lambda p: p.mkdir(),
    "answer_is_symlink": lambda p: (p.parent / "real.json").write_text(json.dumps(good())) or p.symlink_to(p.parent / "real.json"),
    "deep_nesting": wtext("[" * 100000 + "]" * 100000),
    "swap_two_bouts": mut(swap_two),
    "all_yorikiri": mut(all_same("yorikiri")),
    "all_oshidashi": mut(all_same("oshidashi")),
}
M = "hatakikomi_or_hikiotoshi"  # the official hatakikomi / hikiotoshi are scored as this one class
pairs = [("yorikiri", "oshidashi"), ("oshidashi", "yorikiri"), ("yoritaoshi", "yorikiri"), ("oshitaoshi", "oshidashi"),
         (M, "hatakikomi"), (M, "hikiotoshi"), (M, "tsukiotoshi"), ("yoritaoshi", "tsukiotoshi"),
         ("uwatenage", "shitatenage"), ("shitatenage", "uwatenage"), ("kotenage", "uwatenage"), ("uwatenage", "kotenage"),
         ("okuridashi", "oshidashi"), ("okuridashi", "yorikiri"), ("oshitaoshi", "tsukiotoshi"),
         ("kotenage", "tsukiotoshi"), ("kotenage", M), ("yorikiri", "yoritaoshi"), ("shitatenage", "sukuinage"),
         ("uwatenage", "uwatedashinage"), ("shitatenage", "shitatedashinage"), (M, "katasukashi")]
if M in gt.values():
    k = first_with(M)
    for name, v in [("slash", "hatakikomi/hikiotoshi"), ("hyphen", "hatakikomi-or-hikiotoshi"),
                    ("space", "hatakikomi or hikiotoshi"), ("reversed", "hikiotoshi_or_hatakikomi"),
                    ("upper", M.upper())]:
        cases[f"merged_code_{name}"] = setv(k, v)
for a, b in pairs:
    if a in gt.values():
        cases[f"all_{a}_called_{b}"] = mut(replace_class(a, b))
        k = first_with(a)
        cases[f"one_{a}_called_{b}"] = setv(k, b)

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
