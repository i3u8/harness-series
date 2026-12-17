# usage: source env.sh <172|173|174> <sandbox-name>
V=$1; S=$2; B=/workspace/harness-series/2026-12-06
export CX=$B/tools/c$V/node_modules/.bin/codex
export HOME=$B/sb/$S/home CODEX_HOME=$B/sb/$S/home/.codex
export XDG_CONFIG_HOME=$HOME/.config XDG_DATA_HOME=$HOME/.local/share XDG_STATE_HOME=$HOME/.local/state XDG_CACHE_HOME=$HOME/.cache
mkdir -p $CODEX_HOME $XDG_CONFIG_HOME
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY CODEX_API_KEY OPENAI_BASE_URL OPENROUTER_API_KEY GITHUB_TOKEN GH_TOKEN
export MOCK_KEY=mock-not-a-real-key
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
export HTTPS_PROXY=http://127.0.0.1:18899 HTTP_PROXY=http://127.0.0.1:18899 https_proxy=http://127.0.0.1:18899 http_proxy=http://127.0.0.1:18899 ALL_PROXY=http://127.0.0.1:18899
