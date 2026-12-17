# E3: explicit reviewer on 0.177; custom provider on alpha; resume of an alpha (auto-review) thread by 0.177
B=/workspace/harness-series/2026-12-13
summ() { for f in $B/logs/req/$1/*responses.meta.json; do python3 - "$f" <<'PY'
import json,sys;m=json.load(open(sys.argv[1]));t=json.loads(m['headers'].get('x-codex-turn-metadata','{}'))
print("   req", sys.argv[1].split('/')[-1][:3], t.get('thread_source'), 'auto_review_enabled=',t.get('auto_review_enabled'))
PY
done; }
run() { # tag ver mode cfgextra... -- args
  T=$1; V=$2; M=$3; shift 3; source $B/env.sh $V $T; rm -rf $B/logs/req/$T $CODEX_HOME/sessions
  python3 $B/mkcfg.py $CODEX_HOME $T $M "$@" >/dev/null; }
X() { cd $B/proj; echo "\$ codex exec $*"; timeout 120 $CX exec "$@" </dev/null 2>&1 | grep -E "approval request failed|Automatic approval review failed|declined|WARNING: This thread|^approval:" | sed 's/\\\\n.*//' | cut -c1-200; }
echo "### 0.177.4, openai provider, -c approvals_reviewer=\"auto_review\""
run e3a 177 openai; export OPENAI_API_KEY=mock-not-a-real-key
X -c 'approvals_reviewer="auto_review"' "RUN:touch $B/outside/e3a.txt ESC"; summ e3a
echo "### 0.177.4, openai provider, config.toml approvals_reviewer = \"auto_review\""
run e3b 177 openai 'approvals_reviewer = "auto_review"'; export OPENAI_API_KEY=mock-not-a-real-key
X "RUN:touch $B/outside/e3b.txt ESC"; summ e3b
echo "### 0.176.0-alpha.22, custom provider, no reviewer"
run e3c 176a22 custom; X "RUN:touch $B/outside/e3c.txt ESC"; summ e3c
echo "### thread started on 0.176.0-alpha.22 (openai default), resumed by 0.177.4"
run e3d 176a22 openai; export OPENAI_API_KEY=mock-not-a-real-key
X "say hi"; export CX=$B/tools/c177/node_modules/.bin/codex
cd $B/proj; echo "\$ (0.177.4) codex exec resume --last \"RUN:touch $B/outside/e3d.txt ESC\""; timeout 120 $CX exec resume --last "RUN:touch $B/outside/e3d.txt ESC" </dev/null 2>&1 | grep -E "approval request failed|Automatic approval review failed|declined|WARNING: This thread|^approval:" | sed 's/\\\\n.*//' | cut -c1-200; summ e3d
unset OPENAI_API_KEY
