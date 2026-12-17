# E5b: after trusting in the TUI: exec runs the plugin hook; then edit record.py (bundle content changes) and exec again
B=/workspace/harness-series/2026-12-13; T=tui-hk177
source $B/env.sh 177 $T; cd $B/proj
R=$CODEX_HOME/plugins/cache/test/sample/local
calls() { C=$(find $CODEX_HOME/plugins/data -name calls 2>/dev/null | head -1); [ -n "$C" ] && wc -l < $C || echo 0; }
echo "\$ codex exec \"RUN:echo ok\"    # hook trusted in /hooks"
timeout 60 $CX exec "RUN:echo ok" </dev/null 2>&1 | grep -E "^hook:" ; echo "  -> calls=$(calls)"
echo "# append one comment line to record.py (hooks.json unchanged)"; echo "# edited" >> $R/record.py
echo "\$ codex exec \"RUN:echo ok\""
timeout 60 $CX exec "RUN:echo ok" </dev/null 2>&1 | grep -E "^hook:|hook" ; echo "  -> calls=$(calls)"
echo "# remove the appended line again (bundle back to the trusted content)"; sed -i '$d' $R/record.py
echo "\$ codex exec \"RUN:echo ok\""
timeout 60 $CX exec "RUN:echo ok" </dev/null 2>&1 | grep -E "^hook:" ; echo "  -> calls=$(calls)"
