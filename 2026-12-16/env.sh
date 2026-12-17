# usage: source env.sh <ver> <sandbox-dir>   (sets fake HOME inside sandbox; mock on 8853; outbound via dead proxy)
export HOME=$2/home
export ANTHROPIC_BASE_URL=http://127.0.0.1:${MOCK_PORT:-8853} ANTHROPIC_API_KEY=dummy-key-for-local-mock-0000
export HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 NO_PROXY=127.0.0.1,localhost
export DISABLE_AUTOUPDATER=1 DISABLE_TELEMETRY=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 TERM=xterm-256color COLORTERM=truecolor
export PATH=/workspace/harness-series/2026-12-16/tools/cc$1/node_modules/.bin:/usr/local/bin:/usr/bin:/bin
unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME
