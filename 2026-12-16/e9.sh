#!/bin/bash
# E9: damaged ~/.claude.json in claude -p, with and without CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP=1 (2.1.346 vs 2.1.348)
W=/workspace/harness-series/2026-12-16; cd $W; OUT=logs/e9.txt; : > $OUT
for v in 346 348; do for r in 0 1; do
 n=e9-$v-$r
 ./runp.sh $v $n 'first run' --output-format text > /dev/null     # creates ~/.claude/backups/.claude.json.backup.*
 h=$W/sb/$n/home; head -c 200 $h/.claude.json > $h/.claude.json.tmp && mv $h/.claude.json.tmp $h/.claude.json   # cut mid-file
 PRE=$([ $r = 1 ] && echo "export CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP=1" || echo true)
 { echo "################ $v  CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP=$([ $r = 1 ] && echo 1 || echo unset)  (~/.claude.json cut to 200 bytes)"
   echo "\$ claude -p 'second run'"
   KEEP=1 PRE="$PRE" timeout 60 ./runp.sh $v $n 'second run' --output-format text 2>&1
   echo "after: ~/.claude.json valid JSON? $(python3 -c "import json;json.load(open('$h/.claude.json'));print('yes')" 2>/dev/null || echo no); files: $(ls -a $h | grep claude.json | tr '\n' ' ')"
 } >> $OUT
done; done; cat $OUT
