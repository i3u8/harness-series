#!/bin/bash
# cache.sh <ver> <model> <case> : two print-mode turns in one session, thinking low -> high (and optional tool change via TOOLS2)
W=/workspace/harness-series/2026-12-02; V=$1; M=$2; C=$3
pkill -f "python3 mock.py"; sleep 0.5; (cd $W/mock && MOCK_LOG=$W/logs/req-$C.jsonl nohup python3 mock.py > $W/logs/mock.out 2>&1 &); sleep 0.8
rm -rf $W/sb/$C; rm -f $W/logs/req-$C.jsonl
bash -c "source $W/env.sh $V $C >/dev/null && python3 $W/mkcfg.py \$PI_CODING_AGENT_DIR && cd $W/proj && pi -p 'turn one' --model mock/$M --thinking low ${TOOLS1:+--tools $TOOLS1} -a >/dev/null 2>&1; id=\$(ls -t \$PI_CODING_AGENT_DIR/sessions/*/*.jsonl | head -1 | sed 's/.*_//; s/.jsonl//'); pi -p 'turn two' --session \$id --thinking ${TH2:-high} ${TOOLS2:+--tools $TOOLS2} -a >/dev/null 2>&1"
