# status.sh <tag> <outname> : open /status, go to Configuration tab, capture, close
T=$1; O=$2
tmux -L $T send-keys -t cx Escape; sleep 0.5; tmux -L $T send-keys -t cx C-u; sleep 0.3
tmux -L $T send-keys -t cx -l "/status"
for i in $(seq 1 20); do sleep 0.3; tmux -L $T capture-pane -p -t cx | grep -q "show current session configuration" && break; done
tmux -L $T send-keys -t cx Enter
for i in $(seq 1 20); do sleep 0.3; tmux -L $T capture-pane -p -t cx | grep -q "Session status" && break; done
tmux -L $T send-keys -t cx Right; sleep 1
tmux -L $T capture-pane -e -p -t cx > shots/$O.ansi
tmux -L $T capture-pane -p -t cx | grep -E "Permissions|Session status|Server:" 
tmux -L $T send-keys -t cx Escape; sleep 0.5
