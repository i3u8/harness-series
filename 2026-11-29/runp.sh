#!/bin/bash
# usage: runp.sh <ver> <mode> <onFailure:block|none> <prompt>
W=/workspace/harness-series/2026-11-29; V=$1; M=$2; OF=$3; S=p-$V-$M-$OF
rm -rf $W/sb/$S; mkdir -p $W/sb/$S/home/.claude; python3 $W/mkcfg.py $W/sb/$S/home/.claude $W/proj
OFJ=""; [ "$OF" = block ] && OFJ=',"onFailure":"block"'
echo "{\"hooks\":{\"PreSkillShellCommand\":[{\"matcher\":\"Bash|PowerShell\",\"hooks\":[{\"type\":\"command\",\"command\":\"W=$W MODE=$M $W/hooks/modes.sh\"$OFJ}]}]}}" > $W/sb/$S/home/.claude/settings.json
cd $W/proj && source $W/env.sh $V $S && claude -p "$4" --output-format json --debug-file $W/logs/debug-$S.log 2>&1
