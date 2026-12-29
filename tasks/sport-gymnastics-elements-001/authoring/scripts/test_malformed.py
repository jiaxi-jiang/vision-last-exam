#!/usr/bin/env python3
"""Run tests/test.sh against malformed / adversarial answers for sport-gymnastics-elements-001; each must
give reward 0 with exit 0. Also checks the oracle (reward 1) and the solution/solve.sh oracle.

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
gt = json.loads((task / "tests/gt.json").read_text())["clips"]
vocab = json.loads((task / "environment/assets/vocabulary.json").read_text())
name_of = {e["code"]: e["element"] for e in vocab}
code_of = {(e["code"][:2], e["element"]): e["code"] for e in vocab}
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


def clip_with(name):
    return next(k for k in ids if name_of[gt[k]] == name)


def near(clip, old, new):
    """Same clip, the vocabulary entry whose name differs only by old -> new (one-feature near miss)."""
    code = gt[clip]
    alt = code_of[(code[:2], name_of[code].replace(old, new))]
    assert alt != code
    return setv(clip, alt)


def swap(a, b):
    def f(o):
        o[a], o[b] = o[b], o[a]
    return mut(f)


def swap_any(o):
    a = ids[0]; b = next(k for k in ids if o[k] != o[a]); o[a], o[b] = o[b], o[a]


def majority_per_apparatus(o):
    from collections import Counter
    for k in o:
        o[k] = Counter(v for v in gt.values() if v[:2] == gt[k][:2]).most_common(1)[0][0]


def wrong_prefix(o):
    k = next(k for k in ids if gt[k].startswith("FX")); o[k] = "BB" + gt[k][2:]


c_lt10 = next(k for k in ids if int(gt[k][2:]) < 10)
c_fx2 = clip_with("salto backward stretched with 2 twist")
c_fx3 = clip_with("salto backward stretched with 3 twist")
c_fxdt = clip_with("double salto backward tucked")
c_bbdp = clip_with("double salto backward piked")
c_ubds = clip_with("(swing forward) double salto backward stretched")
c_vtyl = clip_with("round-off, flic-flac on, stretched salto backward off")
c_vt15 = clip_with("round-off, flic-flac on, stretched salto backward with 1.5 turn off")
c_ubcp = clip_with("counter piked over high bar to hang")
c_ubcs = clip_with("counter straddle over high bar to hang")
c_bbt = clip_with("salto forward tucked to cross stand")
c_bbp = clip_with("salto forward piked to cross stand")
c_bbso = clip_with("salto backward stretched-step out (feet land successively)")
c_bblt = clip_with("salto backward stretched with legs together")
c_vths = clip_with("handspring forward on, stretched salto forward with 1.5 turn off")
c_vtrh = clip_with("round-off, flic-flac with 0.5 turn on, stretched salto forward with 1.5 turn off")

cases = {
    "missing_file": lambda p: None,
    "empty_file": wtext(""),
    "whitespace_only": wtext("  \n"),
    "invalid_json": wtext("{\"c01\": "),
    "root_list": wobj([good()]),
    "root_null": wtext("null"),
    "root_string": wtext("\"c01\""),
    "nested_under_clips": wobj({"clips": good()}),
    "gt_file_copy": wobj({"task": "vle/sport-gymnastics-elements-001", "clips": good()}),
    "missing_clip": mut(lambda o: o.pop(ids[5])),
    "extra_clip_c44": mut(lambda o: o.__setitem__("c44", "VT01")),
    "extra_notes_key": mut(lambda o: o.__setitem__("notes", "VT01")),
    "duplicate_key": wtext("{" + body(good()) + f",\"{first}\":\"VT01\"" + "}"),
    "whitespace_colliding_key": wtext("{" + body(good()) + f",\"{first} \":\"VT01\"" + "}"),
    "uppercase_key": mut(lambda o: o.__setitem__(first.upper(), o.pop(first))),
    "unpadded_key": mut(lambda o: o.__setitem__("c1", o.pop("c01"))),
    "array_value": setv(first, [gt[first]]),
    "two_codes_array": setv(first, [gt[first], "VT01"]),
    "null_value": setv(first, None),
    "empty_string": setv(first, ""),
    "object_value": setv(first, {"code": gt[first]}),
    "integer_value": setv(first, int(gt[first][2:])),
    "lowercase_code": setv(first, gt[first].lower()),
    "padded_code": setv(first, " " + gt[first]),
    "unpadded_number": setv(c_lt10, gt[c_lt10][:2] + str(int(gt[c_lt10][2:]))),
    "element_name_not_code": setv(first, name_of[gt[first]]),
    "unknown_code_VT41": setv(first, "VT41"),
    "unknown_code_FX00": setv(first, "FX00"),
    "unknown_prefix_HB": setv(first, "HB01"),
    "nan_token": wtext(json.dumps(good()).replace(f"\"{first}\": \"{gt[first]}\"", f"\"{first}\": NaN", 1)),
    "infinity_token": wtext(json.dumps(good()).replace(f"\"{first}\": \"{gt[first]}\"", f"\"{first}\": Infinity", 1)),
    "float_token": wtext(json.dumps(good()).replace(f"\"{first}\": \"{gt[first]}\"", f"\"{first}\": 22.0", 1)),
    "utf16_encoding": wtext(json.dumps(good()), enc="utf-16"),
    "oversize_file": wtext(json.dumps(good()) + " " * 70000),
    "answer_is_directory": lambda p: p.mkdir(),
    "answer_is_symlink": lambda p: (p.parent / "real.json").write_text(json.dumps(good())) or p.symlink_to(p.parent / "real.json"),
    "deep_nesting": wtext("[" * 100000 + "]" * 100000),
    "swap_two_clips": mut(swap_any),
    "wrong_apparatus_prefix": mut(wrong_prefix),
    "majority_code_per_apparatus": mut(majority_per_apparatus),
    "fx_2_twist_called_2.5": near(c_fx2, "with 2 twist", "with 2.5 twist"),
    "fx_2_twist_called_1.5": near(c_fx2, "with 2 twist", "with 1.5 twist"),
    "fx_3_twist_called_2.5": near(c_fx3, "with 3 twist", "with 2.5 twist"),
    "fx_double_tuck_called_pike": near(c_fxdt, "tucked", "piked"),
    "bb_double_pike_called_tuck": near(c_bbdp, "piked", "tucked"),
    "ub_double_layout_called_pike": near(c_ubds, "stretched", "piked"),
    "vt_yurchenko_layout_given_full": setv(c_vtyl, code_of[("VT", "round-off, flic-flac on, stretched salto backward with 1 turn off")]),
    "vt_yurchenko_1.5_called_2": near(c_vt15, "1.5 turn", "2 turn"),
    "vt_handspring_entry_called_rudi_entry": setv(c_vths, gt[c_vtrh]),
    "ub_counter_pike_vs_straddle_swapped": swap(c_ubcp, c_ubcs),
    "bb_front_tuck_vs_pike_swapped": swap(c_bbt, c_bbp),
    "bb_stepout_vs_legs_together_swapped": swap(c_bbso, c_bblt),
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
