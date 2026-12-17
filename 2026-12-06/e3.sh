# E3: exec, default config (no approval_policy), model asks to run an escalated write outside the workspace
B=/workspace/harness-series/2026-12-06; mkdir -p $B/outside
for v in 172 174; do
  source $B/env.sh $v e3-$v; rm -rf $B/logs/req/e3-$v $B/outside/e3-$v.txt
  python3 $B/mkcfg.py $CODEX_HOME e3-$v custom >/dev/null
  echo "\$ codex exec \"RUN:touch $B/outside/e3-$v.txt ESC\""
  (cd $B/proj && timeout 90 $CX exec "RUN:touch $B/outside/e3-$v.txt ESC" < /dev/null 2>&1)
  echo "exit=$?  file exists? $(test -e $B/outside/e3-$v.txt && echo YES || echo no)"
done
