#!/usr/bin/env bash
# Reference oracle: writes the scored ground-truth code of each bout (the Japan Sumo Association's
# officially recorded kimarite; hatakikomi and hikiotoshi scored as one class).
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"b01":"oshidashi","b02":"hatakikomi_or_hikiotoshi","b03":"uwatenage","b04":"yorikiri","b05":"shitatenage","b06":"oshidashi","b07":"oshitaoshi","b08":"oshidashi","b09":"yorikiri","b10":"kotenage","b11":"okuridashi","b12":"oshidashi","b13":"hatakikomi_or_hikiotoshi","b14":"uwatenage","b15":"oshidashi","b16":"oshitaoshi","b17":"yoritaoshi","b18":"okuridashi","b19":"kotenage","b20":"uwatenage","b21":"uwatenage","b22":"okuridashi","b23":"yoritaoshi","b24":"hatakikomi_or_hikiotoshi","b25":"hatakikomi_or_hikiotoshi","b26":"yoritaoshi","b27":"hatakikomi_or_hikiotoshi","b28":"yorikiri","b29":"okuridashi","b30":"hatakikomi_or_hikiotoshi"}
JSON
