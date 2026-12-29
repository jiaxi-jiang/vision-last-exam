#!/usr/bin/env python3
"""Map review-clip frame indices to source times. Usage: f2t.py <logs_dir> <id> f1 f2 ..."""
import json, sys
L = json.load(open(f"{sys.argv[1]}/{sys.argv[2]}_boxes.json"))
print(sys.argv[2], " ".join(f"f{f}={L[int(f)].get('src_t')}(s{L[int(f)].get('seg')})" for f in sys.argv[3:]))
