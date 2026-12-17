# E1: exec request body per version x provider (custom mock provider vs built-in openai provider via openai_base_url)
B=/workspace/harness-series/2026-12-06
for v in 172 173 174; do for mode in custom openai; do
  source $B/env.sh $v e1-$mode-$v; rm -rf $B/logs/req/e1-$mode-$v
  python3 $B/mkcfg.py $CODEX_HOME e1-$mode-$v $mode >/dev/null
  [ $mode = openai ] && export OPENAI_API_KEY=mock-not-a-real-key
  (cd $B/proj && timeout 60 $CX exec "say hi" > $B/logs/e1-$mode-$v.out 2>&1)
  unset OPENAI_API_KEY
done; done
