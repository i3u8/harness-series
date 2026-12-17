#!/bin/bash
# PreSkillShellCommand guard: log raw stdin, block anything containing "rm -rf"
IN=$(cat)
echo "$IN" >> "${GUARD_LOG:-/tmp/guard.jsonl}"
if echo "$IN" | grep -q 'rm -rf'; then
  echo "rm -rf is not allowed in skill-injected shell" >&2
  exit 2
fi
exit 0
