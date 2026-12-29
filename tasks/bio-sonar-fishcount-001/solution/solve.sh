#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"c1": 26, "c2": 14, "c3": 25, "c4": 17, "c5": 36, "c6": 19, "c7": 39}
JSON
