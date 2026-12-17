# E2: explicit model_reasoning_summary in config, codex exec
B=/workspace/harness-series/2026-12-06
for v in 172 174; do for s in detailed none; do for mode in custom openai; do
  T=e2-$mode-$s-$v; source $B/env.sh $v $T; rm -rf $B/logs/req/$T
  python3 $B/mkcfg.py $CODEX_HOME $T $mode "model_reasoning_summary = \"$s\"" 'approval_policy = "never"' 'supports_websockets = false' >/dev/null
  [ $mode = openai ] && export OPENAI_API_KEY=mock-not-a-real-key
  (cd $B/proj && timeout 60 $CX exec "say hi" </dev/null > $B/logs/$T.out 2>&1); unset OPENAI_API_KEY
  echo "$T banner: $(grep '^reasoning summaries' $B/logs/$T.out)"
done; done; done
