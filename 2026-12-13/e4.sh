# E4: codex cloud / codex apply removal; codex exec --cloud
B=/workspace/harness-series/2026-12-13
for v in 174 177; do
  source $B/env.sh $v e4-$v; python3 $B/mkcfg.py $CODEX_HOME e4-$v custom >/dev/null; cd $B/proj
  echo "################ codex $v"
  for args in "cloud exec --env prod fix-the-bug" "cloud list" "apply task_e_123" "a task_e_123"; do
    echo "\$ codex $args"; timeout 15 $CX $args </dev/null 2>&1 | grep -v '^\s*$' | head -4 | cut -c1-170; echo "  -> exit=${PIPESTATUS[0]}"
  done
  echo "\$ codex exec --cloud \"say hi\""; timeout 30 $CX exec --cloud "say hi" </dev/null 2>&1 | grep -v '^\s*$' | head -4 | cut -c1-170; echo "  -> exit=${PIPESTATUS[0]}"
done
