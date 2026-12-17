#!/bin/bash
# usage: run.sh <ver> <sandbox> [hook:yes|no] -- launches claude in tmux session <sandbox>, mock logging to logs/req-<sandbox>.jsonl
W=/workspace/harness-series/2026-11-29; V=$1; S=$2; HOOK=${3:-no}
pkill -f "python3 mock.py" ; sleep 0.5
rm -rf $W/sb/$S; mkdir -p $W/sb/$S/home/.claude
( cd $W/mock && MOCK_LOG=$W/logs/req-$S.jsonl nohup python3 mock.py > $W/logs/mock-$S.out 2>&1 & )
python3 $W/mkcfg.py $W/sb/$S/home/.claude $W/proj
if [ "$HOOK" = yes ]; then
cat > $W/sb/$S/home/.claude/settings.json <<J
{"hooks":{"PreSkillShellCommand":[{"matcher":"Bash|PowerShell","hooks":[{"type":"command","command":"GUARD_LOG=$W/logs/guard-$S.jsonl $W/hooks/guard.sh","onFailure":"block"}]}]}}
J
fi
tmux kill-session -t $S 2>/dev/null
tmux new-session -d -s $S -x 120 -y 40 "cd $W/proj && source $W/env.sh $V $S && claude --debug-file $W/logs/debug-$S.log; sleep 600"
sleep 1
