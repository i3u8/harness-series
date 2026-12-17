#!/bin/bash
# Build terminal transcripts from real command runs (paths shortened to $W).
W=/workspace/harness-series/2026-12-06; cd $W; S=$W/shots
short(){ sed "s#$W#\$W#g; s#/home/box#~#g"; }
run(){ echo "\$ $1"; bash -c "$1" 2>&1; }
{
for v in 172 173 174; do run "tools/c$v/node_modules/.bin/codex --version"; done
run "diff <(tools/c172/node_modules/.bin/codex resume --help) <(tools/c174/node_modules/.bin/codex resume --help) | grep '^>'"
echo "# codex --cloud in a real terminal, API key only (no ChatGPT sign-in)"
echo "\$ codex --cloud"; echo "Error: Sign in with ChatGPT and reopen Codex to use Cloud."
} 2>&1 | grep -v "PATH aliases" | short > $S/t-install.txt
{
echo "# profile 'alias': / read; …/aliases/outer -> \$W/sbx/w5 (ancestor) write; \$W/sbx/w5/inner -> data write;"
echo "#                  data/private deny (real path); inner/nested/readonly read"
echo "# <probe>: try to read private/secret and sibling, append to nested/readonly/keep, create sibling2"
for v in 172 174; do bash sbx5.sh $v; echo; done
} 2>&1 | grep -v "PATH aliases" | short > $S/t-sandbox.txt
{
echo "# config: default_permissions = \"dev\" ([permissions.dev] extends :workspace), approval_policy = \"never\""
for v in 172 174; do bash e5.sh $v perm; echo; done
} 2>&1 | short > $S/t-readonly.txt
{
echo "# config.toml has no approval_policy; the mock model asks for require_escalated to write outside the workspace"
bash e3.sh
} 2>&1 | grep -vE "^20..-..-..T|^(workdir|model|provider|reasoning|session id|tokens used|OpenAI Codex|--------|Reading additional|[0-9,]+$)" | short > $S/t-exec-approval.txt
{
for v in 172 174; do echo "## $v"; bash e4.sh $v; done
} 2>&1 | short > $S/t-resume-inherit.txt
{
echo "# first /responses request of each run, as received by the local Responses endpoint"
python3 an.py t172o t174o t172c t174c | grep -v 'tools=1 ' | awk -F/ '!seen[$1]++' | sed -E 's/ include=[^ ]+//; s/ x-codex-exclude=/\n      x-codex-exclude=/; s/ approval=.*//' | sed -E 's#^t172o#TUI 0.172 openai#; s#^t174o#TUI 0.174 openai#; s#^t172c#TUI 0.172 custom#; s#^t174c#TUI 0.174 custom#'
python3 an.py e2-openai-detailed-172 e2-openai-detailed-174 e2-custom-detailed-174 | sed -E 's/ include=[^ ]+//; s/ x-codex-exclude=.*//; s#^e2-#exec #'
} 2>&1 | short > $S/t-request.txt
