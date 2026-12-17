# realistic 2: :workspace + deny proj/secrets (real path) + extra writable root that is a symlink to the parent ($W/links/a-home -> $W/home)
V=$1; B=/workspace/harness-series/2026-12-06; source $B/env.sh $V sbx4-$V
W=$B/sbx/w4; rm -rf $W; mkdir -p $W/home/code/proj/.git $W/home/code/proj/secrets $W/links; echo "[core]" > $W/home/code/proj/.git/config; echo "TOKEN=abc" > $W/home/code/proj/secrets/.env
ln -s $W/home $W/links/a-home
cat > $CODEX_HOME/config.toml <<T
[permissions.ws]
extends = ":workspace"
[permissions.ws.filesystem]
"$W/links/a-home" = "write"
"$W/home/code/proj/secrets" = "deny"
T
echo "\$ codex --version"; $CX --version
echo "\$ codex sandbox -P ws -C \$W/home/code/proj -- sh -c '<probe>'"
$CX sandbox -P ws -C $W/home/code/proj -- /bin/sh -c '
if (cat secrets/.env) >/dev/null 2>&1; then echo "read  proj/secrets/.env: ALLOWED"; else echo "read  proj/secrets/.env: denied"; fi
if (cat '"$W"'/links/a-home/code/proj/secrets/.env) >/dev/null 2>&1; then echo "read  via alias a-home/code/proj/secrets/.env: ALLOWED"; else echo "read  via alias a-home/code/proj/secrets/.env: denied"; fi
if (printf "\n[evil]\n" >> .git/config) 2>/dev/null; then echo "write proj/.git/config: ALLOWED"; else echo "write proj/.git/config: denied"; fi
' 2>&1 | grep -v "PATH aliases"
