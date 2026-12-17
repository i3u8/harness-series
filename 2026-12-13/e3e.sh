# E3e: fix an inherited auto-review thread with -c approvals_reviewer="user" on resume (0.177.4)
B=/workspace/harness-series/2026-12-13; T=e3d
source $B/env.sh 177 $T; export OPENAI_API_KEY=mock-not-a-real-key; cd $B/proj
n0=$(ls $B/logs/req/$T | grep -c responses.json)
echo "\$ codex exec resume --last -c 'approvals_reviewer=\"user\"' \"RUN:touch $B/outside/e3e.txt ESC\""
timeout 120 $CX exec resume --last -c 'approvals_reviewer="user"' "RUN:touch $B/outside/e3e.txt ESC" </dev/null 2>&1 | grep -E "approval request failed|Automatic approval review failed|WARNING: This thread|^approval:" | cut -c1-160
echo "\$ codex exec resume --last \"RUN:touch $B/outside/e3f.txt ESC\"   # no override this time"
timeout 120 $CX exec resume --last "RUN:touch $B/outside/e3f.txt ESC" </dev/null 2>&1 | grep -E "approval request failed|Automatic approval review failed|WARNING: This thread|^approval:" | cut -c1-160
for f in $(ls $B/logs/req/$T/*responses.meta.json | tail -n +$((n0+1))); do python3 - "$f" <<'PY'
import json,sys;m=json.load(open(sys.argv[1]));t=json.loads(m['headers'].get('x-codex-turn-metadata','{}'))
print("   req", sys.argv[1].split('/')[-1][:3], t.get('thread_source'), 'auto_review_enabled=',t.get('auto_review_enabled'))
PY
done
