#!/bin/sh
# UserPromptSubmit hook: append stdin JSON to $HOOK_LOG
cat >> "${HOOK_LOG:-/dev/null}"; echo >> "${HOOK_LOG:-/dev/null}"
exit 0
