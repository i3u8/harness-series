#!/bin/bash
# E7: UserPromptSubmit hook stdin with an image attached (stream-json input), 2.1.346 vs 2.1.348
W=/workspace/harness-series/2026-12-16; cd $W
for v in 346 348; do
 SB=$W/sb/e7-$v; rm -rf --one-file-system $SB; mkdir -p $SB/home/.claude $SB/proj; python3 mkcfg.py $SB/home $SB/proj $v
 echo "{\"hooks\":{\"UserPromptSubmit\":[{\"hooks\":[{\"type\":\"command\",\"command\":\"HOOK_LOG=$SB/hook.jsonl $W/hooks/dump.sh\"}]}]}}" > $SB/home/.claude/settings.json
 bwrap --ro-bind / / --tmpfs /tmp --proc /proc --dev /dev --bind $SB $SB --unshare-pid --die-with-parent \
  bash -c "cd $SB/proj && source $W/env.sh $v $SB && claude -p --input-format stream-json --output-format stream-json --verbose < $W/hooks/img-msg.jsonl > $SB/out.jsonl 2>&1"
 cp $SB/hook.jsonl logs/hook-ups-$v.jsonl 2>/dev/null
 echo "== $v"; python3 -c "
import json,sys
for l in open('$SB/hook.jsonl'):
    l=l.strip()
    if l: d=json.loads(l); print(json.dumps(d,indent=1)[:1500])
"
done
