# usage: source envoc.sh <name>
W=/workspace/harness-series/2026-11-25
export XDG_DATA_HOME=$W/sb/$1/data XDG_CONFIG_HOME=$W/sb/$1/config XDG_STATE_HOME=$W/sb/$1/state XDG_CACHE_HOME=$W/sb/$1/cache
export OPENCODE_DISABLE_AUTOUPDATE=1
export PATH=$W/tools/oc241/node_modules/.bin:$PATH
mkdir -p $XDG_DATA_HOME $XDG_CONFIG_HOME/opencode $XDG_STATE_HOME $XDG_CACHE_HOME
