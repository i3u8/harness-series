#!/bin/sh
# managed UserPromptSubmit hook that misbehaves on purpose: MODE=fail|timeout|badjson|missing
cat >/dev/null
case "$MODE" in
  fail) echo "policy server unreachable" >&2; exit 1;;
  timeout) sleep 5;;
  badjson) echo '{"decision": "block", reason: oops'; exit 0;;
esac
