#!/bin/sh
cat >/dev/null
case "$MODE" in
  schema) echo '{"continue": "maybe", "decision": 42}';;
  wrongevent) echo '{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}';;
  trunc) printf '{"decision":';;
esac
exit 0
