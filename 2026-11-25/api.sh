# usage: api.sh METHOD PATH [json]
PW=$(cat /workspace/harness-series/2026-11-25/logs/pw-${SRV:-a}.txt); PORT=${PORT:-4699}
if [ -n "$3" ]; then curl -s -u opencode:$PW -X $1 -H 'content-type: application/json' -H "x-opencode-directory: ${DIR:-/workspace/harness-series/2026-11-25/proj}" -d "$3" 127.0.0.1:$PORT$2; else curl -s -u opencode:$PW -X $1 -H "x-opencode-directory: ${DIR:-/workspace/harness-series/2026-11-25/proj}" 127.0.0.1:$PORT$2; fi; echo
