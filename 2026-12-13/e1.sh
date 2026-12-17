# E1: -c / --config legacy-key gate, 0.174 vs 0.177
B=/workspace/harness-series/2026-12-13
for v in 174 177; do
  source $B/env.sh $v e1-$v; python3 $B/mkcfg.py $CODEX_HOME e1-$v custom >/dev/null; cd $B/proj
  echo "################ codex $v"
  while IFS= read -r kv; do
    echo "\$ codex exec -c '$kv' \"say hi\""
    timeout 60 $CX exec -c "$kv" "say hi" </dev/null > $B/logs/e1-$v.tmp 2>&1; rc=$?
    grep -vE "^(workdir|provider|sandbox|session id|OpenAI Codex|-----|tokens used|[0-9,]+$|user$|codex$|say hi$)" $B/logs/e1-$v.tmp | grep -v '^\s*$' | head -6
    echo "  -> exit=$rc"
  done <<'KV'
model_reasoning_effort="high"
approval_policy="never"
shell_environment_policy.inherit="all"
model_providers.mock.request_max_retries=1
tui.max_conversation_width=100
sandbox_permissions=["disk-full-read-access"]
not_a_real_key=1
features.not_a_real_feature=true
KV
done
