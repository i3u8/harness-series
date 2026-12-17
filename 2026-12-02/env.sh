# usage: source env.sh <161|170> <sandbox>   (isolated HOME / XDG / PI_CODING_AGENT_DIR, fake key, local mock only)
W=/workspace/harness-series/2026-12-02
S=$W/sb/$2
export HOME=$S/home XDG_CONFIG_HOME=$S/xdg/config XDG_DATA_HOME=$S/xdg/data XDG_CACHE_HOME=$S/xdg/cache XDG_STATE_HOME=$S/xdg/state
export PI_CODING_AGENT_DIR=$S/agent
export TERM=xterm-256color COLORTERM=truecolor
export PATH=$W/tools/p$1/node_modules/.bin:/usr/local/bin:/usr/bin:/bin
export HTTPS_PROXY=http://${PROXY_TAG:-$2}:x@127.0.0.1:18888 HTTP_PROXY=http://${PROXY_TAG:-$2}:x@127.0.0.1:18888 https_proxy=http://${PROXY_TAG:-$2}:x@127.0.0.1:18888 http_proxy=http://${PROXY_TAG:-$2}:x@127.0.0.1:18888 NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_EXTRA_CA_CERTS=$W/mock/ca.pem
unset ANTHROPIC_API_KEY OPENAI_API_KEY GITHUB_TOKEN GH_TOKEN COPILOT_GITHUB_TOKEN OPENROUTER_API_KEY
mkdir -p $HOME $XDG_CONFIG_HOME $XDG_DATA_HOME $XDG_CACHE_HOME $XDG_STATE_HOME $PI_CODING_AGENT_DIR
