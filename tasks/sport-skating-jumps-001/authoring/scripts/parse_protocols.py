#!/usr/bin/env python3
"""Parse ISU 'Judges Details per Skater' PDFs (via pdftotext -layout) into JSON.

Usage: python -I parse_protocols.py <protocol_dir> <out_json>
Each PDF is named <event>_<M|W>_FS.pdf. Only the executed-element list, info column,
'x' bonus flag, starting number, name, nation and deductions line are extracted.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

JUMP_TOK = re.compile(r"^(?:([1-4])(T|S|Lo|F|Lz|A)|1?(Eu))([<>!eq*]*)$")
HEAD = re.compile(r"^\s+(\d+)\s+(.+?)\s{2,}([A-Z]{3})\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s*$")
ELEM = re.compile(r"^\s+(\d{1,2})\s+(\S+)\s+(.*?)\s*(\d+\.\d\d)\s*(x?)\s+(-?\d+\.\d\d)\s+(.*)$")


def parse_pdf(path):
    txt = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
    skaters, cur = [], None
    for line in txt.splitlines():
        m = HEAD.match(line)
        if m:
            cur = dict(rank=int(m.group(1)), name=m.group(2).strip(), nation=m.group(3), start_no=int(m.group(4)),
                       tss=float(m.group(5)), tes=float(m.group(6)), pcs=float(m.group(7)), ded=float(m.group(8)),
                       elements=[], deductions_line="")
            skaters.append(cur)
            continue
        if cur is None:
            continue
        if "Deductions:" in line:
            cur["deductions_line"] = re.sub(r"\s+", " ", line.strip())
            continue
        e = ELEM.match(line)
        if e and len(cur["elements"]) < 13 and int(e.group(1)) == len(cur["elements"]) + 1:
            cur["elements"].append(dict(no=int(e.group(1)), code=e.group(2), info=e.group(3).strip(),
                                        base=float(e.group(4)), x=e.group(5) == "x", goe=float(e.group(6))))
    return skaters


def jump_parts(code):
    parts = code.split("+")
    toks = [p for p in parts if p not in ("SEQ", "COMBO", "REP")]
    parsed = []
    for t in toks:
        m = JUMP_TOK.match(t)
        if not m:
            return None
        if m.group(3):
            parsed.append(dict(rot=1, type="Eu", marks=m.group(4)))
        else:
            parsed.append(dict(rot=int(m.group(1)), type=m.group(2), marks=m.group(4)))
    return dict(jumps=parsed, suffix=[p for p in parts if p in ("SEQ", "COMBO", "REP")])


def main():
    d, out = Path(sys.argv[1]), Path(sys.argv[2])
    res = {}
    for pdf in sorted(d.glob("*_FS.pdf")):
        ev, g, _ = pdf.stem.split("_")
        sk = parse_pdf(pdf)
        for s in sk:
            jel = []
            for el in s["elements"]:
                jp = jump_parts(el["code"])
                if jp is not None:
                    jel.append(dict(no=el["no"], code=el["code"], info=el["info"], x=el["x"], **jp))
            marks = "".join(j["marks"] for e in jel for j in e["jumps"]) + "".join(e["info"].replace("F", "") for e in jel)
            s["jump_elements"] = jel
            s["n_jump_elements"] = len(jel)
            s["jump_marks"] = marks
            s["suffixes"] = sorted({x for e in jel for x in e["suffix"]})
            s["falls_in_jumps"] = sum("F" in e["info"] for e in jel)
            s["clean"] = marks == "" and set(s["suffixes"]) <= {"SEQ"}
        res[f"{ev}_{g}"] = sk
    out.write_text(json.dumps(res, indent=1))
    for k, sk in res.items():
        print(k, len(sk), "skaters;", "clean:", [(s["rank"], s["name"], s["n_jump_elements"], s["falls_in_jumps"]) for s in sk if s["clean"]])


if __name__ == "__main__":
    main()
