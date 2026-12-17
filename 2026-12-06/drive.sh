# drive.sh <ver> <mode> <tag> "<prompt>" [cfg...]: start TUI, skip onboarding prompts, send prompt, save ansi capture
B=/workspace/harness-series/2026-12-06; V=$1; MODE=$2; TAG=$3; P=$4; shift 4
bash $B/tui.sh $V $MODE $TAG "$@"; mkdir -p $B/sb/tui-$TAG/home/run; chmod 700 $B/sb/tui-$TAG/home/run
for i in $(seq 1 45); do sleep 1; s=$(tmux -L $TAG capture-pane -p -t cx)
  if echo "$s" | grep -q "Use existing model"; then tmux -L $TAG send-keys -t cx Down; sleep 0.3; tmux -L $TAG send-keys -t cx Enter; sleep 3; continue; fi
  if echo "$s" | grep -q "Ask Codex to do anything\|Implement {feature}\|context left\|for shortcuts"; then break; fi
done
tmux -L $TAG send-keys -t cx -l "$P"; sleep 0.5; tmux -L $TAG send-keys -t cx Enter
for i in $(seq 1 40); do sleep 1; tmux -L $TAG capture-pane -p -t cx | grep -q "Tool output was\|OK from mock" && break; done; sleep 1
tmux -L $TAG capture-pane -e -p -t cx > $B/shots/$TAG.ansi
