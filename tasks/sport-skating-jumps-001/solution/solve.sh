#!/usr/bin/env bash
# Reference oracle: writes the technical panels' official jump calls (ISU judges' details per skater).
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'JSON' > "$workspace/answer.json"
{"p1_e1":["4T"],"p1_e2":["3A","3T"],"p1_e3":["3A"],"p1_e4":["3Lo"],"p1_e5":["3Lz","1Eu","3S","2A"],"p1_e6":["3F"],"p2_e1":["2A"],"p2_e2":["3Lz","3T"],"p2_e3":["3F"],"p2_e4":["3F","1Eu","3S","2A"],"p2_e5":["3Lz"],"p2_e6":["3Lo"],"p3_e1":["4Lo"],"p3_e2":["4S"],"p3_e3":["4T","3T"],"p3_e4":["4T"],"p3_e5":["1A","1Eu","3S","2A"],"p3_e6":["3F"],"p4_e1":["3S"],"p4_e2":["3Lz","3T"],"p4_e3":["3Lo"],"p4_e4":["3F","2A","2A"],"p4_e5":["3Lz"],"p4_e6":["3F"],"p5_e1":["2S"],"p5_e2":["3A","1Eu","3S"],"p5_e3":["2Lo"],"p5_e4":["1A"],"p5_e5":["3F","3T"],"p5_e6":["3Lz"]}
JSON
