# slash.sh <tag> <cmd> : type a slash command and run it
T=$1; C=$2
tmux -L $T send-keys -t cx Escape; sleep 0.3; tmux -L $T send-keys -t cx -l "$C"
for i in $(seq 1 20); do sleep 0.3; tmux -L $T capture-pane -p -t cx | grep -qE "^\s*› $C\s" && break; done
sleep 0.5; tmux -L $T send-keys -t cx Enter; sleep 2.5
