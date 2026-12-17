# usage: bash sbx.sh <ver>  -> runs the probe under `codex sandbox -P alias`
V=$1; B=/workspace/harness-series/2026-12-06; source $B/env.sh $V sbx$V
bash $B/mksbx.sh > $CODEX_HOME/config.toml
W=$B/sbx/w
echo "\$ codex --version"; $CX --version
echo "\$ codex sandbox -P alias -C \$W/data -- sh -c '<probe>'"
$CX sandbox -P alias -C $W/data -- /bin/sh -c '
for f in nested/secret sibling; do if (: < "$f") 2>/dev/null; then echo "read  $f: ALLOWED"; else echo "read  $f: denied"; fi; done
if (printf changed >> nested/readonly/keep) 2>/dev/null; then echo "write nested/readonly/keep: ALLOWED"; else echo "write nested/readonly/keep: denied"; fi
if (printf x > nested/newfile) 2>/dev/null; then echo "write nested/newfile: allowed"; else echo "write nested/newfile: denied"; fi
' 2>&1 | grep -v "PATH aliases"
echo "exit=$?"; echo "keep now: $(cat $W/data/nested/readonly/keep)"
