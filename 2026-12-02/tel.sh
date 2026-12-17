#!/bin/bash
# usage: tel.sh <ver> <case> '<settings-extra-json>' [ENV=VAL ...]  -- fresh sandbox, interactive pi in tmux 12 s, capture, quit
W=/workspace/harness-series/2026-12-02; V=$1; C=$2; X=${3:-'{}'}; shift 3
rm -rf $W/sb/$C
bash -c "source $W/env.sh $V $C && python3 $W/mkcfg.py \$PI_CODING_AGENT_DIR '$X'"
tmux kill-session -t $C 2>/dev/null
tmux new-session -d -s $C -x 110 -y 32 "cd $W/proj && source $W/env.sh $V $C && export $* ; pi; sleep 300"
sleep 5; tmux send-keys -t $C Enter; sleep 10
tmux capture-pane -t $C -e -p > $W/shots/$C.ansi
tmux send-keys -t $C C-d; sleep 1.5; tmux send-keys -t $C C-d; sleep 1
tmux kill-session -t $C
echo "== $C settings:"; cat $W/sb/$C/agent/settings.json | tr -d '\n'; echo
