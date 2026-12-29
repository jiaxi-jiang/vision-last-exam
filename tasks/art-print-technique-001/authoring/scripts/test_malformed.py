#!/usr/bin/env python3
"""Run tests/test.sh against malformed / adversarial answers for art-print-technique-001; each must give
reward 0 and exit 0. Also checks the oracle (solution/solve.sh -> reward 1) and the no-answer case.

Usage: python3 test_malformed.py <task_dir> <scratch_dir> [python_bin]
"""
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
gt = json.loads((task / "tests/gt.json").read_text())["labels"]
ids = sorted(gt)
first = ids[0]


def run(writer):
    ws = scratch / "ws"; logs = scratch / "logs"
    shutil.rmtree(ws, ignore_errors=True); shutil.rmtree(logs, ignore_errors=True)
    ws.mkdir(parents=True); logs.mkdir(parents=True)
    writer(ws)
    env = dict(os.environ, VLE_WORKSPACE_DIR=str(ws), VLE_LOG_DIR=str(logs), VLE_PYTHON=py)
    p = subprocess.run(["bash", str(task / "tests/test.sh")], env=env, capture_output=True, text=True)
    rew = (logs / "reward.txt").read_text().strip() if (logs / "reward.txt").exists() else None
    return p.returncode, rew


def wtext(s, enc="utf-8"):
    return lambda ws: (ws / "answer.json").write_bytes(s.encode(enc))


def wobj(o):
    return wtext(json.dumps(o))


def good():
    return dict(gt)


def mut(fn):
    o = good(); fn(o); return wobj(o)


def body(o):
    return ",".join(f"\"{k}\":\"{v}\"" for k, v in o.items())


def swap_two(o):
    a = ids[0]; b = next(k for k in ids if o[k] != o[a]); o[a], o[b] = o[b], o[a]


def one_wrong(o):
    k = ids[-1]; o[k] = "etching" if o[k] != "etching" else "drypoint"


def etching_drypoint(o):
    k = next(k for k in ids if o[k] == "drypoint"); o[k] = "etching"


def most_common(o):
    c = Counter(gt.values()).most_common(1)[0][0]
    for k in o:
        o[k] = c


def oracle(ws):
    env = dict(os.environ, VLE_WORKSPACE_DIR=str(ws))
    subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True)


def rel(label):
    return wtext(json.dumps(good()).replace(f"\"{first}\": \"{gt[first]}\"", f"\"{first}\": {label}", 1))


cases = {
    "missing_file": lambda ws: None,
    "empty_file": wtext(""),
    "whitespace_only": wtext("  \n"),
    "invalid_json": wtext("{\"q01\": "),
    "root_list": wobj([good()]),
    "root_null": wtext("null"),
    "root_string": wtext("\"q01\""),
    "nested_under_key": wobj({"labels": good()}),
    "missing_item": mut(lambda o: o.pop(ids[5])),
    "extra_item": mut(lambda o: o.__setitem__("q%02d" % (len(ids) + 1), "etching")),
    "extra_notes_key": mut(lambda o: o.__setitem__("notes", "x")),
    "duplicate_key": wtext("{" + body(good()) + f",\"{first}\":\"etching\"" + "}"),
    "whitespace_colliding_key": wtext("{" + body(good()) + f",\"{first} \":\"etching\"" + "}"),
    "unpadded_key": mut(lambda o: o.__setitem__(first.replace("q0", "q"), o.pop(first))),
    "three_digit_key": mut(lambda o: o.__setitem__(first.replace("q", "q0"), o.pop(first))),
    "uppercase_key": mut(lambda o: o.__setitem__(first.upper(), o.pop(first))),
    "prefixed_label": mut(lambda o: o.__setitem__(first, "technique: " + o[first])),
    "capitalised_label": mut(lambda o: o.__setitem__(first, o[first].capitalize())),
    "space_instead_of_underscore": mut(lambda o: [o.__setitem__(k, o[k].replace("_", " ")) for k in ids]),
    "stipple_engraving_spelled_out": mut(lambda o: [o.__setitem__(k, "stipple engraving") for k in ids if o[k] == "stipple"]),
    "hyphenated_wood_engraving": mut(lambda o: [o.__setitem__(k, "wood-engraving") for k in ids if o[k] == "wood_engraving"]),
    "padded_label": mut(lambda o: o.__setitem__(first, " " + o[first])),
    "null_label": mut(lambda o: o.__setitem__(first, None)),
    "integer_label": mut(lambda o: o.__setitem__(first, 3)),
    "list_label": mut(lambda o: o.__setitem__(first, [o[first]])),
    "unknown_class": mut(lambda o: o.__setitem__(first, "aquatint")),
    "nan_token": rel("NaN"),
    "infinity_token": rel("Infinity"),
    "float_label": rel("7.0"),
    "utf16_encoding": wtext(json.dumps(good()), enc="utf-16"),
    "latin1_non_utf8": lambda ws: (ws / "answer.json").write_bytes(b'{"q01": "\xe9"}'),
    "oversize_file": wtext(json.dumps(good()) + " " * 70000),
    "answer_is_directory": lambda ws: (ws / "answer.json").mkdir(),
    "answer_is_symlink": lambda ws: ((ws / "real.json").write_text(json.dumps(good())), (ws / "answer.json").symlink_to(ws / "real.json")),
    "deep_nesting": wtext("[" * 100000 + "]" * 100000),
    "swap_two_different_classes": mut(swap_two),
    "one_label_wrong": mut(one_wrong),
    "drypoint_called_etching": mut(etching_drypoint),
    "most_common_class_everywhere": mut(most_common),
    "constant_label_etching": wobj({k: "etching" for k in ids}),
}

fails = 0
for name, w in cases.items():
    code, rew = run(w)
    ok = code == 0 and rew == "0"
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:32s} exit={code} reward={rew}")
code, rew = run(oracle)
ok = code == 0 and rew == "1"; fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'oracle (solution/solve.sh)':32s} exit={code} reward={rew}")
code, rew = run(wobj(good()))
ok = code == 0 and rew == "1"; fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'gt_as_answer':32s} exit={code} reward={rew}")
print(f"{len(cases)} adversarial cases + 2 positive; failures: {fails}")
sys.exit(1 if fails else 0)
