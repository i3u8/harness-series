# usage: source env.sh <332|330> <sandbox-name>
W=/workspace/harness-series/2026-11-29
export HOME=$W/sb/$2/home CLAUDE_CONFIG_DIR=$W/sb/$2/home/.claude
export ANTHROPIC_BASE_URL=http://127.0.0.1:${MOCK_PORT:-8787} ANTHROPIC_API_KEY=dummy-key-for-local-mock-0000
export DISABLE_AUTOUPDATER=1 TERM=xterm-256color COLORTERM=truecolor
export PATH=$W/tools/cc$1/node_modules/.bin:/usr/local/bin:/usr/bin:/bin
mkdir -p $CLAUDE_CONFIG_DIR
