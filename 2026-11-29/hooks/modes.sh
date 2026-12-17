#!/bin/bash
IN=$(cat); echo "$IN" >> "$W/logs/modes-$MODE.jsonl"
case "$MODE" in
  jsondeny) echo "$IN" | grep -q 'rm -rf' && echo '{"hookSpecificOutput":{"hookEventName":"PreSkillShellCommand","permissionDecision":"deny","permissionDecisionReason":"json deny: destructive pattern"}}'; exit 0;;
  stop) echo '{"continue":false,"stopReason":"skill shell frozen by policy"}'; exit 0;;
  fail) exit 1;;
  ask) echo '{"hookSpecificOutput":{"hookEventName":"PreSkillShellCommand","permissionDecision":"ask"}}'; exit 0;;
esac
