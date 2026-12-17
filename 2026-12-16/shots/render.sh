#!/bin/bash
# transcripts -> PNG (render_term.py); TUI ANSI captures -> trimmed -> PNG (ansi2png.py)
W=/workspace/harness-series/2026-12-16; cd $W; P=shots/png
python3 render_term.py shots/t-rm-matrix.txt $P/rm-guard-command-vs-script.png "Claude Code 2.1.346 vs 2.1.348: what the model gets back"
python3 render_term.py shots/t-stand-in.txt $P/rm-stand-in-on-path.png "2.1.347+: an rm stand-in goes first on PATH"
python3 render_term.py shots/t-scripts-348.txt $P/rm-guard-scripts-348.png "2.1.348: rm inside scripts"
python3 render_term.py shots/t-temp-config.txt $P/rm-guard-temp-config-dir.png "CLAUDE_CONFIG_DIR under /tmp switches the stand-in off"
python3 render_term.py shots/t-compact.txt $P/compact-continue-instruction.png "after /compact: 2.1.346 vs 2.1.348"
python3 render_term.py shots/t-hook-attachments.txt $P/user-prompt-submit-attachments.png "UserPromptSubmit hook stdin: 2.1.346 vs 2.1.348"
python3 render_term.py shots/t-managed-hook.txt $P/managed-hook-warning.png "claude -p with a failing managed hook"
python3 render_term.py shots/t-config-restore.txt $P/config-restore-from-backup.png "damaged ~/.claude.json in claude -p"
python3 render_term.py shots/t-xargs-rule.txt $P/xargs-rm-allow-rule.png "Bash(rm *) no longer covers xargs rm (2.1.347+)"
for v in 346 348; do
  python3 - shots/tui-script-$v.ansi shots/tui-script-$v.trim.ansi <<'P'
import re,sys
L=open(sys.argv[1]).read().split("\n"); plain=lambda s: re.sub(r"\x1b\[[0-9;:]*m","",s)
out=[l for l in L if plain(l).strip() and "Debug mode" not in plain(l)]
out=[l.replace("/workspace/harness-series/2026-12-16/sb/","…/sb/") for l in out]
open(sys.argv[2],"w").write("\n".join(out)+"\n")
P
  python3 ansi2png.py shots/tui-script-$v.trim.ansi $P/tui-script-rm-$v.png "claude 2.1.$v (bypass permissions): CALLBASH: sh ./cleanup.sh"
done
