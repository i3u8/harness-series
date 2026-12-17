# wait.sh <tag> : skip onboarding until prompt ready
TAG=$1
for i in $(seq 1 45); do sleep 1; s=$(tmux -L $TAG capture-pane -p -t cx)
  if echo "$s" | grep -q "Use existing model"; then tmux -L $TAG send-keys -t cx Down; sleep 0.3; tmux -L $TAG send-keys -t cx Enter; sleep 3; continue; fi
  if echo "$s" | grep -qi "trust the contents\|Do you trust"; then tmux -L $TAG send-keys -t cx Enter; sleep 2; continue; fi
  if echo "$s" | grep -q "Ask Codex to do anything\|Implement {feature}\|context left\|for shortcuts"; then break; fi
done
