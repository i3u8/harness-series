#!/bin/bash
# usage: tui.sh <ver> <name> [claude args...]  -- interactive claude in tmux session cc16-<name>, inside the same bwrap sandbox as runp.sh
W=/workspace/harness-series/2026-12-16; V=$1; N=$2; shift 2
SB=$W/sb/$N
[ -z "$KEEP" ] && { rm -rf --one-file-system "$SB"; mkdir -p $SB/home/.claude $SB/proj $SB/home/Documents; echo "proj file" > $SB/proj/README.md; python3 $W/mkcfg.py $SB/home $SB/proj $V; }
[ -n "$SETTINGS" ] && echo "$SETTINGS" > $SB/home/.claude/settings.json
tmux kill-session -t cc16-$N 2>/dev/null
tmux new-session -d -s cc16-$N -x ${COLS:-110} -y ${ROWS:-36} "bwrap --ro-bind / / --tmpfs /tmp --proc /proc --dev /dev --bind $SB $SB --unshare-pid --die-with-parent bash -c 'cd $SB/proj && source $W/env.sh $V $SB && ${PRE:-true}; claude --debug-file $SB/debug.log $*'; sleep 900"
