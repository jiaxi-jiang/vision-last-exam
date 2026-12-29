#!/usr/bin/env bash
# Reference oracle: writes the IJF-recorded (judobase) technique of each of the 30 scoring throws.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"c01":"seoi-nage","c02":"o-soto-gaeshi","c03":"tani-otoshi","c04":"kata-guruma","c05":"kata-guruma","c06":"uchi-mata","c07":"o-soto-gari","c08":"tai-otoshi","c09":"ura-nage","c10":"o-soto-gaeshi","c11":"uchi-mata","c12":"o-uchi-gari","c13":"o-goshi","c14":"o-soto-gari","c15":"uchi-mata","c16":"tomoe-nage","c17":"o-goshi","c18":"uchi-mata","c19":"uchi-mata","c20":"koshi-guruma","c21":"kata-guruma","c22":"uchi-mata-sukashi","c23":"sode-tsurikomi-goshi","c24":"ashi-guruma","c25":"uchi-mata","c26":"ko-soto-gari","c27":"o-soto-gari","c28":"ura-nage","c29":"soto-makikomi","c30":"kata-guruma"}
JSON
