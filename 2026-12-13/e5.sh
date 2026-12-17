# E5: hooks declared in an Agent Plugin's plugin.json, 0.174 vs 0.177
B=/workspace/harness-series/2026-12-13
for v in 174 177; do
  T=e5-$v; source $B/env.sh $v $T; rm -rf $CODEX_HOME/plugins $B/logs/req/$T
  python3 $B/mkcfg.py $CODEX_HOME $T custom 'approval_policy = "never"' '[features]\nplugins = true\nhooks = true' '[plugins."sample@test"]\nenabled = true' >/dev/null
  bash $B/mkplugin.sh $CODEX_HOME; cd $B/proj
  echo "################ codex $v"
  for flag in "" "--dangerously-bypass-hook-trust"; do
    echo "\$ codex exec $flag \"RUN:echo ok\""
    timeout 60 $CX exec $flag "RUN:echo ok" </dev/null 2>&1 | grep -iE "hook|plugin|^exec|echo ok|Tool output|warning" | grep -v "^RUN" | head -8 | cut -c1-180
    C=$(find $CODEX_HOME/plugins/data -name calls 2>/dev/null | head -1)
    echo "  -> PLUGIN_DATA/calls: $( [ -n "$C" ] && wc -l < $C || echo 'none') ; data dirs: $(ls $CODEX_HOME/plugins/data 2>/dev/null | tr '\n' ' ')"
  done
done
