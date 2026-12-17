# tui.sh <ver> <mode custom|openai> <tag> [extra cfg...] : start codex TUI in its own tmux server (-L <tag>) with an explicit isolated env
B=/workspace/harness-series/2026-12-13; V=$1; MODE=$2; TAG=$3; shift 3
source $B/env.sh $V tui-$TAG; rm -rf $B/logs/req/$TAG
export TMPDIR=$HOME/tmp; mkdir -p $TMPDIR
python3 $B/mkcfg.py $CODEX_HOME $TAG $MODE "$@" >/dev/null
K=""; [ $MODE = openai ] && { echo mock-not-a-real-key | $CX login --with-api-key >/dev/null 2>&1; K="OPENAI_API_KEY=mock-not-a-real-key"; }
tmux -L $TAG kill-server 2>/dev/null
tmux -L $TAG -f /dev/null new-session -d -s cx -x 110 -y 34 "cd $B/proj && env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=$HOME CODEX_HOME=$CODEX_HOME TMPDIR=$TMPDIR XDG_CONFIG_HOME=$XDG_CONFIG_HOME XDG_DATA_HOME=$XDG_DATA_HOME XDG_STATE_HOME=$XDG_STATE_HOME XDG_CACHE_HOME=$XDG_CACHE_HOME XDG_RUNTIME_DIR=$HOME/run MOCK_KEY=$MOCK_KEY HTTPS_PROXY=$HTTPS_PROXY HTTP_PROXY=$HTTP_PROXY https_proxy=$HTTPS_PROXY http_proxy=$HTTP_PROXY ALL_PROXY=$HTTPS_PROXY NO_PROXY=$NO_PROXY no_proxy=$NO_PROXY LANG=C.UTF-8 $K TERM=xterm-256color $CX $CXARGS; sleep 900"
