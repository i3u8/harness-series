#!/bin/bash
# Build terminal transcripts from the real run logs (lines filtered, text unchanged; paths shortened to $W).
W=/workspace/harness-series/2026-12-13; cd $W; S=$W/shots
short(){ sed "s#$W#\$W#g; s#/home/box#~#g"; }
# 1: -c legacy-key gate (e1). keep the command, the error and exit lines; drop the long exec WARNING block
{ echo "# same config.toml for both versions; every run: codex exec -c '<key=value>' \"say hi\""
  grep -E "^#{5,}|^\\\$ codex|^Error:|^  -> exit|^approval:" logs/e1.txt | sed 's/^################ /## /'
} | short > $S/t-config.txt
# 2: cloud / apply removal (e4)
{ grep -vE "^Usage:|^       codex|^For more|tip:" logs/e4.txt | sed 's/^################ /## /'; } | short > $S/t-cloud.txt
# 3: default reviewer: one default-config exec run per version (logs/e2-<v>-default.out)
{ echo "# built-in openai provider; config.toml sets neither approval_policy nor approvals_reviewer."
  echo "# The model asks for require_escalated to create a file outside the workspace."
  for v in 174 175 176a22 177; do
    case $v in 176a22) n=0.176.0-alpha.22;; 174) n=0.174.0;; 175) n=0.175.0;; 177) n=0.177.4;; esac
    echo; echo "## $n"; echo "\$ codex exec \"RUN:touch \$W/outside/e2-$v-default.txt ESC\""
    grep -E "WARNING: This thread|^approval:|Rejected" logs/e2-$v-default.out | sed -E 's/.*CreateProcess \{ message: "Rejected\(\\"/Rejected: /; s/\\\\n.*//; s/\\"\)" \}$//' | awk '!seen[$0]++'
    echo "model requests: $(ls logs/req/e2-$v-default | grep -c responses.json)   file created: $(test -e outside/e2-$v-default.txt && echo yes || echo no)"
  done
} | short > $S/t-reviewer.txt
{ echo "# per-request metadata recorded by the model endpoint (x-codex-turn-metadata)"
  grep -E "^e2-(174|175|176a22|177)-default" logs/e2-176a22.txt | sed -E 's/ turn / /'
} | short > $S/t-reviewer-meta.txt
{ echo "# thread created by 0.176.0-alpha.22 (built-in openai provider, no reviewer set), then resumed by 0.177.4"
  sed -n '/^### thread started/,$p' logs/e3.txt | grep -vE "^###|^exec_command failed|^ declined" | sed -E 's/^\$ \(0.177.4\) /$ /; s/^\$ codex exec say hi/$ codex exec "say hi"            # 0.176.0-alpha.22/; s/(resume --last "RUN.*ESC")$/\1    # 0.177.4/; s/.*CreateProcess \{ message: "Rejected\(\\"/  Rejected: /'
  grep -vE "^exec_command failed|ERROR codex_app_server|WARNING: This thread" logs/e3e.txt | sed -E 's/.*CreateProcess \{ message: "Rejected\(\\"/  Rejected: /; s/\\"\)" \}$//'
} | short > $S/t-resume-reviewer.txt
# 5: plugin hooks (e5 + e5b)
{ echo "# hooks-only Agent Plugin: plugin.json -> extensions.com.openai.hooks -> PreToolUse ^Bash$ -> record.py writes \$PLUGIN_DATA/calls"
  grep -vE "^Tool output was|^exec$|^/bin/bash" logs/e5.txt | awk '!(/warning: `--dangerously/ && seen[$0]++)' | sed 's/^################ /## /'
  echo; echo "## 0.177.4 after trusting the hook in /hooks"; cat logs/e5b.txt; } | short > $S/t-plugin-hooks.txt
# 6: hook deny output (e7)
{ echo "# \$CODEX_HOME/hooks.json: PreToolUse ^Bash$ -> deny, reason \"policy: no network uploads from this repo\""
  grep -vE "ERROR codex_core" logs/e7.txt | uniq | sed 's/^################ /## /'; } | short > $S/t-hook-deny.txt
wc -l $S/t-*.txt
