#!/bin/bash
# E3: gemini provider left core. usage: e3.sh <ver>
W=/workspace/harness-series/2026-12-09; V=$1
source $W/env.sh $V e3b; bash $W/killsb.sh $SB; rm -rf $SB; source $W/env.sh $V e3b
mkdir -p $HERMES_HOME; printf 'model:\n  provider: gemini\n  default: gemini-3-flash\nsecurity:\n  allow_lazy_installs: true\n' > $HERMES_HOME/config.yaml
export GEMINI_API_KEY=FAKE_TEST_KEY
: > $W/logs/sink-e3-$V.jsonl; L0=$(wc -l < $W/logs/sink.jsonl 2>/dev/null || echo 0)
cd /tmp; timeout 200 $HERMES_BIN chat -q "hello" 2>&1 | tail -n 12; echo "exit=${PIPESTATUS[0]}"
echo "== outbound CONNECTs during run:"; tail -n +$((L0+1)) $W/logs/sink.jsonl 2>/dev/null | cut -c1-160
bash $W/killsb.sh $SB
