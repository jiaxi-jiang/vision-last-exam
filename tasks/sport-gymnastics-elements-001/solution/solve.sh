#!/usr/bin/env bash
# Reference oracle: writes the FineGym (gym288) element labels of the 43 clips, mapped to the task's codes.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"c01":"FX22","c02":"UB03","c03":"BB13","c04":"VT31","c05":"BB46","c06":"BB06","c07":"FX26","c08":"UB45","c09":"FX29","c10":"FX31","c11":"UB08","c12":"VT13","c13":"UB51","c14":"VT11","c15":"UB49","c16":"FX30","c17":"BB37","c18":"VT15","c19":"FX20","c20":"BB08","c21":"FX27","c22":"UB33","c23":"VT16","c24":"FX12","c25":"VT12","c26":"VT20","c27":"FX26","c28":"UB35","c29":"VT19","c30":"FX03","c31":"BB41","c32":"FX21","c33":"VT01","c34":"VT28","c35":"UB36","c36":"BB15","c37":"UB43","c38":"BB16","c39":"VT02","c40":"UB32","c41":"UB52","c42":"BB43","c43":"BB42"}
JSON
