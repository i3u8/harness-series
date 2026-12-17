# E6: config.toml says approval_policy = "on-request" explicitly; and auto_review reviewer handling an escalation in exec
B=/workspace/harness-series/2026-12-06; V=$1
source $B/env.sh $V e6-$V; rm -rf $B/logs/req/e6-$V $B/logs/req/e6r-$V $CODEX_HOME/sessions; cd $B/proj
python3 $B/mkcfg.py $CODEX_HOME e6-$V custom 'approval_policy = "on-request"' >/dev/null
echo '# config.toml: approval_policy = "on-request"'
echo "\$ codex exec \"say hi\""; timeout 60 $CX exec "say hi" </dev/null 2>&1 | grep -E "^(approval|WARNING)"
python3 $B/mkcfg.py $CODEX_HOME e6r-$V custom 'approval_policy = "on-request"' 'approvals_reviewer = "auto_review"' >/dev/null
echo '# config.toml: approval_policy = "on-request", approvals_reviewer = "auto_review"'
echo "\$ codex exec \"RUN:touch $B/outside/e6-$V.txt ESC\""; timeout 90 $CX exec "RUN:touch $B/outside/e6-$V.txt ESC" </dev/null 2>&1 | grep -vE "^20..-..-..T|^(workdir|model|provider|sandbox|reasoning|session id|tokens used|OpenAI Codex|-----|[0-9,]+$)" | head -12
echo "file exists? $(test -e $B/outside/e6-$V.txt && echo YES || echo no)"
