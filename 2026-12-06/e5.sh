# E5: start read-only, then cold-resume twice under a writable default; each turn tries to write into the workspace
B=/workspace/harness-series/2026-12-06; V=$1; CFG=${2:-ws}
source $B/env.sh $V e5-$CFG-$V; rm -rf $B/logs/req/e5-$CFG-$V $CODEX_HOME/sessions; rm -f $B/proj/ro-$V-*.txt
if [ $CFG = ws ]; then python3 $B/mkcfg.py $CODEX_HOME e5-$CFG-$V custom 'sandbox_mode = "workspace-write"' 'approval_policy = "never"' >/dev/null
else python3 $B/mkcfg.py $CODEX_HOME e5-$CFG-$V custom 'default_permissions = "dev"' 'approval_policy = "never"' '[permissions.dev]\nextends = ":workspace"\n[permissions.dev.filesystem]\n"/workspace/harness-series/2026-12-06/proj/secrets" = "deny"' >/dev/null; fi
cd $B/proj
echo "\$ codex exec -s read-only \"RUN:touch ro-$V-0.txt\""; timeout 60 $CX exec -s read-only "RUN:touch ro-$V-0.txt" </dev/null 2>&1 | grep -E "^(sandbox|approval):|Tool output|denied|Read-only|exited" | head -4
for n in 1 2 3; do
echo "\$ codex exec resume --last \"RUN:touch ro-$V-$n.txt\""; timeout 60 $CX exec resume --last "RUN:touch ro-$V-$n.txt" </dev/null 2>&1 | grep -E "^(sandbox|approval):|Tool output|denied|Read-only|exited" | head -4
done
echo "files created: $(ls ro-$V-*.txt 2>/dev/null | tr '\n' ' ')"
