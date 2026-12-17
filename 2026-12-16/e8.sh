#!/bin/bash
# E8: managed (policy) UserPromptSubmit hook failing in claude -p: stderr vs stdout, 2.1.346 vs 2.1.348.
# /etc is a throwaway overlay inside bwrap; /etc/claude-code/managed-settings.json exists only there.
W=/workspace/harness-series/2026-12-16; cd $W; OUT=logs/e8.txt; : > $OUT
for v in 346 348; do for m in fail timeout badjson missing; do
 SB=$W/sb/e8-$v-$m; rm -rf --one-file-system $SB; mkdir -p $SB/home/.claude $SB/proj; python3 mkcfg.py $SB/home $SB/proj $v
 if [ $m = missing ]; then cmd="$W/hooks/does-not-exist.sh"; else cmd="MODE=$m $W/hooks/bad.sh"; fi
 echo "{\"hooks\":{\"UserPromptSubmit\":[{\"hooks\":[{\"type\":\"command\",\"command\":\"$cmd\",\"timeout\":2}]}]}}" > $SB/managed.json
 bwrap --ro-bind / / --overlay-src /etc --tmp-overlay /etc --tmpfs /tmp --proc /proc --dev /dev --bind $SB $SB --unshare-pid --die-with-parent \
  bash -c "mkdir -p /etc/claude-code && cp $SB/managed.json /etc/claude-code/managed-settings.json && cd $SB/proj && source $W/env.sh $v $SB && claude -p 'say hi' --output-format text > $SB/stdout.txt 2> $SB/stderr.txt; echo \$? > $SB/rc"
 { echo "################ $v  managed hook: $m"; echo "--- stdout:"; cat $SB/stdout.txt; echo "--- stderr:"; cat $SB/stderr.txt; echo "--- exit=$(cat $SB/rc)"; } >> $OUT
done; done
cat $OUT
