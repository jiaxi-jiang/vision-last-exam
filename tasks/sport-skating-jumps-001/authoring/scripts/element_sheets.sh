#!/usr/bin/env bash
# Make a fine contact sheet (0.2 s step, centre crop) before each element caption, to locate take-offs/landings.
# Usage: element_sheets.sh <video> <prefix> "<name> <t0> <t1>" ...
set -euo pipefail
v="$1"; prefix="$2"; shift 2
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
for spec in "$@"; do
  set -- $spec
  /opt/anaconda3/bin/python -I "$here/contact_sheet.py" "$v" "${prefix}_$1.jpg" "$2" "$3" 0.2 8 220 0.15,0.05,0.85,0.95
done
