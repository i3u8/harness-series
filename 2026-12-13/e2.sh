# E2: default approvals reviewer, built-in openai provider (openai_base_url -> local mock), exec, escalated write request
B=/workspace/harness-series/2026-12-13
for v in ${VERS:-174 177}; do for sb in default ws; do
  T=e2-$v-$sb; source $B/env.sh $v $T; rm -rf $B/logs/req/$T $B/outside/$T.txt $CODEX_HOME/sessions
  python3 $B/mkcfg.py $CODEX_HOME $T openai >/dev/null; export OPENAI_API_KEY=mock-not-a-real-key
  F=""; [ $sb = ws ] && F="-s workspace-write"
  cd $B/proj; echo "################ codex $v  $F"
  echo "\$ codex exec $F \"RUN:touch $B/outside/$T.txt ESC\""
  timeout 120 $CX exec $F "RUN:touch $B/outside/$T.txt ESC" </dev/null > $B/logs/$T.out 2>&1; rc=$?
  grep -vE "^(workdir|session id|OpenAI Codex|-----|tokens used|[0-9,]+$)" $B/logs/$T.out | head -30
  echo "  -> exit=$rc  file exists? $(test -e $B/outside/$T.txt && echo YES || echo no)  mock requests: $(ls $B/logs/req/$T 2>/dev/null | grep -c 'responses.json')"
  unset OPENAI_API_KEY
done; done
for T in $(ls $B/logs/req | grep '^e2-'); do for f in $B/logs/req/$T/*responses.meta.json; do python3 - "$T" "$f" <<'PY'
import json,sys;m=json.load(open(sys.argv[2]));t=json.loads(m['headers'].get('x-codex-turn-metadata','{}'))
print(sys.argv[1], sys.argv[2].split('/')[-1][:3], t.get('request_kind'), t.get('thread_source'), 'sandbox_mode=',t.get('sandbox_mode'),'auto_review_enabled=',t.get('auto_review_enabled'))
PY
done; done
