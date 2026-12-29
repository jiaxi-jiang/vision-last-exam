#!/usr/bin/env bash
# Reference oracle: writes the catalogued printmaking technique of each query print.
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"q01":"engraving","q02":"stipple","q03":"wood_engraving","q04":"woodcut","q05":"engraving","q06":"etching","q07":"engraving","q08":"stipple","q09":"stipple","q10":"mezzotint","q11":"etching","q12":"etching","q13":"woodcut","q14":"lithograph","q15":"lithograph","q16":"wood_engraving","q17":"mezzotint","q18":"etching","q19":"drypoint","q20":"woodcut","q21":"stipple","q22":"wood_engraving","q23":"wood_engraving","q24":"lithograph","q25":"engraving","q26":"mezzotint","q27":"woodcut","q28":"lithograph","q29":"engraving","q30":"drypoint","q31":"lithograph","q32":"engraving","q33":"etching","q34":"drypoint","q35":"woodcut","q36":"etching","q37":"mezzotint","q38":"drypoint"}
JSON
