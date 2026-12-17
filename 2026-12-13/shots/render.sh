#!/bin/bash
# render transcripts (render_term.py) and TUI captures (ansi2png.py) to PNG, then webp via Pillow
W=/workspace/harness-series/2026-12-13; cd $W; P=$W/shots/png
python3 render_term.py shots/t-config.txt $P/config-flag-legacy-keys.png "codex exec -c: 0.174.0 vs 0.177.4"
python3 render_term.py shots/t-cloud.txt $P/cloud-apply-removed.png "codex cloud / apply / exec --cloud: 0.174.0 vs 0.177.4"
python3 render_term.py shots/t-reviewer.txt $P/default-reviewer-exec.png "default approvals reviewer in codex exec"
python3 render_term.py shots/t-resume-reviewer.txt $P/resume-keeps-reviewer.png "resume keeps the thread's saved reviewer"
python3 render_term.py shots/t-plugin-hooks.txt $P/plugin-hooks-trust.png "hooks declared in plugin.json: 0.174.0 vs 0.177.4"
python3 render_term.py shots/t-hook-deny.txt $P/hook-deny-output.png "PreToolUse deny: what the model gets back"
for a in "$@"; do :; done
