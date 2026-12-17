# E4: exec resume inherits the saved approval policy / reviewer vs. the current config file
B=/workspace/harness-series/2026-12-06; V=$1
source $B/env.sh $V e4-$V; rm -rf $B/logs/req/e4-$V $CODEX_HOME/sessions
cd $B/proj
python3 $B/mkcfg.py $CODEX_HOME e4-$V custom 'approval_policy = "never"' >/dev/null
echo "# config.toml: approval_policy = \"never\""
echo "\$ codex exec -c approval_policy='\"on-request\"' -c approvals_reviewer='\"auto_review\"' \"say hi\""
timeout 60 $CX exec -c 'approval_policy="on-request"' -c 'approvals_reviewer="auto_review"' "say hi" </dev/null 2>&1 | grep -E "^(approval|WARNING)" 
echo "\$ codex exec resume --last \"say hi again\"      # no overrides"
timeout 60 $CX exec resume --last "say hi again" </dev/null 2>&1 | grep -E "^(approval|WARNING)"
echo "\$ codex exec resume --last -c approval_policy='\"never\"' \"third\""
timeout 60 $CX exec resume --last -c 'approval_policy="never"' "third" </dev/null 2>&1 | grep -E "^(approval|WARNING)"
echo "\$ codex exec resume --last \"fourth\"      # no overrides"
timeout 60 $CX exec resume --last "fourth" </dev/null 2>&1 | grep -E "^(approval|WARNING)"
