# realistic: workspace-write, project has .git (protected read-only), extra writable root is a symlink to the project's parent
V=$1; B=/workspace/harness-series/2026-12-06; source $B/env.sh $V sbx3-$V
W=$B/sbx/w3; rm -rf $W; mkdir -p $W/home/code/proj/.git $W/links; echo "[core]" > $W/home/code/proj/.git/config
ln -s $W/home $W/links/a-home
cat > $CODEX_HOME/config.toml <<T
[permissions.ws]
extends = ":workspace"
[permissions.ws.filesystem]
"$W/links/a-home" = "write"
T
echo "\$ codex --version"; $CX --version
echo "\$ codex sandbox -P ws -C \$W/home/code/proj -- sh -c '<probe>'   # ws = :workspace + write \$W/links/a-home (-> \$W/home)"
$CX sandbox -P ws -C $W/home/code/proj -- /bin/sh -c '
if (printf "\n[evil]\n" >> .git/config) 2>/dev/null; then echo "write proj/.git/config: ALLOWED"; else echo "write proj/.git/config: denied"; fi
if (printf x > ../other.txt) 2>/dev/null; then echo "write home/code/other.txt: allowed"; else echo "write home/code/other.txt: denied"; fi
' 2>&1 | grep -v "PATH aliases"
