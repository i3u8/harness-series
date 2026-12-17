#!/bin/bash
# osc.sh <ver> <case> <token|-> [pi args]  -- restart mock with per-case log, run ptyrun, print tool_result
W=/workspace/harness-series/2026-12-02; C=$2
pkill -f "python3 mock.py"; sleep 0.5; (cd $W/mock && MOCK_LOG=$W/logs/req-$C.jsonl nohup python3 mock.py > $W/logs/mock.out 2>&1 &); sleep 0.8
python3 $W/ptyrun.py "$@"; python3 $W/toolres.py $W/logs/req-$C.jsonl
