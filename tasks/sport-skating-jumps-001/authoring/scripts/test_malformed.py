#!/usr/bin/env python3
"""Run tests/test.sh against malformed / adversarial answers for sport-skating-jumps-001; each must give
reward 0 with exit 0. Also checks the oracle (reward 1) and the solution/solve.sh oracle.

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
gt = json.loads((task / "tests/gt.json").read_text())["elements"]
ids = sorted(gt)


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


def body(o):
    return ",".join(f"\"{k}\":{json.dumps(v)}" for k, v in o.items())


def first_with(pred):
    return next(k for k in ids if pred(gt[k]))


solo = first_with(lambda v: len(v) == 1)
combo = first_with(lambda v: len(v) == 2 and v[0] != v[1])
seq4 = first_with(lambda v: len(v) == 4)
lz = first_with(lambda v: v == ["3Lz"])
quad = first_with(lambda v: v[0].startswith("4"))
axel3 = first_with(lambda v: v == ["3A"])
salchow = first_with(lambda v: v == ["4S"] or v == ["3S"])
popped = first_with(lambda v: v == ["2S"] or v == ["2Lo"] or v == ["1A"])
first = ids[0]


def setv(k, v):
    return mut(lambda o: o.__setitem__(k, v))


def swap_clips(o):
    a = ids[0]; b = next(k for k in ids if o[k] != o[a]); o[a], o[b] = o[b], o[a]


def flip_lutz_flip(o):
    for k in o:
        o[k] = [c.replace("Lz", "@").replace("F", "Lz").replace("@", "F") for c in o[k]]


def one_lz_as_f(o):
    o[lz] = ["3F"]


def eu_dropped(o):
    o[seq4] = [c for c in o[seq4] if c != "1Eu"]


def quad_as_triple(o):
    o[quad] = ["3" + o[quad][0][1:]] + o[quad][1:]


def popped_as_planned(o):
    o[popped] = ["3" + o[popped][0][1:]]


def salchow_as_loop(o):
    o[salchow] = [o[salchow][0][0] + "Lo"]


def lowercase_lo(o):
    k = first_with(lambda v: any("Lo" in c for c in v)); o[k] = [c.replace("Lo", "lo") for c in o[k]]


def all_triple_lutz(o):
    for k in o:
        o[k] = ["3Lz"] * len(o[k])


cases = {
    "missing_file": lambda p: None,
    "empty_file": wtext(""),
    "whitespace_only": wtext("  \n"),
    "invalid_json": wtext("{\"p1_e1\": "),
    "root_list": wobj([good()]),
    "root_null": wtext("null"),
    "root_string": wtext("\"p1_e1\""),
    "nested_under_elements": wobj({"elements": good()}),
    "missing_clip": mut(lambda o: o.pop(ids[5])),
    "extra_clip": mut(lambda o: o.__setitem__("p5_e7", ["3T"])),
    "extra_notes_key": mut(lambda o: o.__setitem__("notes", ["3T"])),
    "duplicate_key": wtext("{" + body(good()) + f",\"{first}\":[\"3T\"]" + "}"),
    "whitespace_colliding_key": wtext("{" + body(good()) + f",\"{first} \":[\"3T\"]" + "}"),
    "uppercase_key": mut(lambda o: o.__setitem__(first.upper(), o.pop(first))),
    "dash_key": mut(lambda o: o.__setitem__(first.replace("_", "-"), o.pop(first))),
    "string_not_array": setv(solo, gt[solo][0]),
    "plus_joined_string": setv(combo, "+".join(gt[combo])),
    "plus_joined_in_array": setv(combo, ["+".join(gt[combo])]),
    "empty_array": setv(solo, []),
    "seven_codes": setv(solo, ["2T"] * 7),
    "null_value": setv(solo, None),
    "nested_array": setv(solo, [gt[solo]]),
    "integer_code": setv(solo, [3]),
    "object_value": setv(solo, {"0": gt[solo][0]}),
    "padded_code": setv(solo, [" " + gt[solo][0]]),
    "lowercase_lo": mut(lowercase_lo),
    "eu_without_digit": mut(lambda o: o.__setitem__(seq4, ["Eu" if c == "1Eu" else c for c in o[seq4]])),
    "seq_suffix": setv(seq4, gt[seq4] + ["SEQ"]),
    "under_rotation_mark": setv(solo, [gt[solo][0] + "<"]),
    "five_rotations": setv(solo, ["5T"]),
    "zero_rotations": setv(solo, ["0T"]),
    "unknown_type_W": setv(solo, ["1W"]),
    "nan_token": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": NaN", 1)),
    "infinity_token": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": [Infinity]", 1)),
    "float_token": wtext(json.dumps(good()).replace(f"\"{first}\": {json.dumps(gt[first])}", f"\"{first}\": [3.0]", 1)),
    "utf16_encoding": wtext(json.dumps(good()), enc="utf-16"),
    "oversize_file": wtext(json.dumps(good()) + " " * 70000),
    "answer_is_directory": lambda p: p.mkdir(),
    "answer_is_symlink": lambda p: (p.parent / "real.json").write_text(json.dumps(good())) or p.symlink_to(p.parent / "real.json"),
    "deep_nesting": wtext("[" * 100000 + "]" * 100000),
    "swap_two_clips": mut(swap_clips),
    "combo_order_reversed": setv(combo, list(reversed(gt[combo]))),
    "all_lutz_flip_swapped": mut(flip_lutz_flip),
    "one_lutz_called_flip": mut(one_lz_as_f),
    "euler_dropped": mut(eu_dropped),
    "quad_called_triple": mut(quad_as_triple),
    "triple_axel_called_double": setv(axel3, ["2A"]),
    "popped_jump_called_as_triple": mut(popped_as_planned),
    "salchow_called_loop": mut(salchow_as_loop),
    "all_triple_lutz_right_counts": mut(all_triple_lutz),
}

fails = 0
for name, w in cases.items():
    code, rew = run(w)
    ok = code == 0 and rew == "0"
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:32s} exit={code} reward={rew}")
code, rew = run(wobj(good()))
ok = code == 0 and rew == "1"
fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'oracle (gt.json)':32s} exit={code} reward={rew}")


def solve_sh(p):
    subprocess.run(["bash", str(task / "solution/solve.sh")], env=dict(os.environ, VLE_WORKSPACE_DIR=str(p.parent)), check=True)


code, rew = run(solve_sh)
ok = code == 0 and rew == "1"
fails += not ok
print(f"{'PASS' if ok else 'FAIL'}  {'oracle (solution/solve.sh)':32s} exit={code} reward={rew}")
print(f"{len(cases)} adversarial cases; failures: {fails}")
sys.exit(1 if fails else 0)
