# usage: cap.sh <tag> <outfile>
tmux -L $1 capture-pane -p -e -t m > $2; tmux -L $1 capture-pane -p -t m
