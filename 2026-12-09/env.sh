# usage: source env.sh <h0236|h100> <sandbox>
W=/workspace/harness-series/2026-12-09
V=$1; S=$2
export SB=$W/sb/$V-$S
mkdir -p $SB/home $SB/xdg/{config,data,cache,state}
export HOME=$SB/home HERMES_HOME=$SB/home/.hermes XDG_CONFIG_HOME=$SB/xdg/config XDG_DATA_HOME=$SB/xdg/data XDG_CACHE_HOME=$SB/xdg/cache XDG_STATE_HOME=$SB/xdg/state
unset OPENAI_API_KEY ANTHROPIC_API_KEY OPENROUTER_API_KEY GEMINI_API_KEY GOOGLE_API_KEY NOUS_API_KEY GITHUB_TOKEN GH_TOKEN XAI_API_KEY
export HTTPS_PROXY=http://127.0.0.1:18999 HTTP_PROXY=http://127.0.0.1:18999 https_proxy=http://127.0.0.1:18999 http_proxy=http://127.0.0.1:18999 NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
export HERMES_BIN="$W/tools/$V/venv/bin/python $W/tools/$V/hermes"
alias hermes="$HERMES_BIN"
hm(){ $W/tools/$V/venv/bin/python $W/tools/$V/hermes "$@"; }
