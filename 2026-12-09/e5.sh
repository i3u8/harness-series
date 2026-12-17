#!/bin/bash
# E5: hermes mcp CLI. usage: e5.sh <ver>
W=/workspace/harness-series/2026-12-09; V=$1
source $W/env.sh $V e5; bash $W/killsb.sh $SB; rm -rf $SB; source $W/env.sh $V e5; . $W/mkcfg.sh e5-$V
PY=$W/tools/$V/venv/bin/python; cd /tmp
run(){ echo "\$ hermes $*"; printf "Y\nY\n" | timeout 90 $HERMES_BIN "$@" 2>&1 | grep -v '^\s*$' | tail -n 14; echo "[exit ${PIPESTATUS[1]}]"; }
run mcp install deepwiki
run mcp add demo --command $PY --args $W/mock/mcp_server.py --connect-timeout 30
run mcp add demo -- $PY $W/mock/mcp_server.py
run mcp list
run mcp disable demo
run mcp list
run mcp enable demo
run mcp list --json
echo "--- config.yaml mcp_servers:"; sed -n '/^mcp_servers:/,$p' $HERMES_HOME/config.yaml
bash $W/killsb.sh $SB
