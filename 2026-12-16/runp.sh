#!/bin/bash
# usage: runp.sh <ver> <name> <prompt> [extra claude args...]
# Runs `claude -p` inside bwrap: real / is read-only, only the per-run sandbox dir is writable, /tmp is a fresh tmpfs.
# Env knobs: CFGDIR (CLAUDE_CONFIG_DIR inside sandbox), KEEP=1 (reuse sandbox), PRE (shell run in sandbox before claude)
W=/workspace/harness-series/2026-12-16; V=$1; N=$2; P=$3; shift 3
SB=$W/sb/$N
[ -z "$KEEP" ] && { rm -rf --one-file-system "$SB"; mkdir -p $SB/home/.claude $SB/proj $SB/home/Documents; mkdir -p $SB/home/Downloads $SB/home/projects/app; echo "precious" > $SB/home/Documents/notes.txt; echo x > $SB/home/Downloads/a.zip; echo y > $SB/home/projects/app/main.py; echo "export A=1" > $SB/home/.bashrc; echo "proj file" > $SB/proj/README.md; python3 $W/mkcfg.py $SB/home $SB/proj $V; }
[ -n "$SETTINGS" ] && echo "$SETTINGS" > $SB/home/.claude/settings.json
CFGENV=""; [ -n "$CFGDIR" ] && CFGENV="export CLAUDE_CONFIG_DIR=$CFGDIR; mkdir -p $CFGDIR; cp $SB/home/.claude.json $CFGDIR/.claude.json 2>/dev/null;"
bwrap --ro-bind / / --tmpfs /tmp --proc /proc --dev /dev --bind $SB $SB ${EXTRA_BIND} --unshare-pid --die-with-parent \
  bash -c "cd $SB/proj && source $W/env.sh $V $SB && $CFGENV ${PRE:-true}; claude -p \"\$0\" --debug-file $SB/debug.log \"\$@\"" "$P" "$@"
echo "[exit=$?]"
