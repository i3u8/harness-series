#!/bin/bash
# E2: subagent step cap. usage: e2.sh <ver> <N>
W=/workspace/harness-series/2026-12-09; V=$1; N=$2
source $W/env.sh $V e2; bash $W/killsb.sh $SB; rm -rf $SB; source $W/env.sh $V e2; . $W/mkcfg.sh e2-$V; rm -rf $W/logs/req/e2-$V
mkdir -p $SB/proj; cd $SB/proj
S=$(date +%s)
timeout 700 $HERMES_BIN chat -q "DELEGATE:$N" 2>&1 | tail -n 25
echo "== elapsed $(( $(date +%s) - S ))s; requests to mock: $(ls $W/logs/req/e2-$V/*.meta.json | wc -l)"
echo "== config delegation.max_iterations: $($HERMES_BIN config get delegation.max_iterations 2>&1 | tail -n 1)"
bash $W/killsb.sh $SB
