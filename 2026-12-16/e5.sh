#!/bin/bash
# E5: /compact then a new prompt; mock records request bodies -> logs/req-compact-<ver>.jsonl
W=/workspace/harness-series/2026-12-16; cd $W; v=$1; s=cc16-t-compact-$v
: > logs/req.jsonl
./tui.sh $v t-compact-$v; sleep 5
send(){ tmux send-keys -t $s -l "$1"; sleep 0.6; tmux send-keys -t $s Enter; sleep ${2:-5}; }
send "rename max_width to max_columns in README.md and tell me when done"
send "/compact" 8
tmux capture-pane -e -p -t $s > shots/compact-$v-after.ansi
send "what was the last thing you did?" 6
tmux capture-pane -e -p -t $s > shots/compact-$v-next.ansi
cp logs/req.jsonl logs/req-compact-$v.jsonl
tmux kill-session -t $s
