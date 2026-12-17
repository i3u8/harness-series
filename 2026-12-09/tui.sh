#!/bin/bash
# usage: tui.sh <ver> <sandbox> <cmd...> : start hermes in an isolated tmux server (-L <ver>-<sandbox>)
W=/workspace/harness-series/2026-12-09; V=$1; S=$2; shift 2
T=$V-$S
tmux -L $T kill-server 2>/dev/null
env -i PATH=/usr/local/bin:/usr/bin:/bin TERM=xterm-256color LANG=C.UTF-8 TZ=Asia/Shanghai bash -c "source $W/env.sh $V $S; tmux -L $T new-session -d -s m -x 110 -y 34 \"cd \$SB; $W/tools/$V/venv/bin/python $W/tools/$V/hermes $*; sleep 600\""
