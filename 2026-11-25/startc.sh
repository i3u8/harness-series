cd /workspace/harness-series/2026-11-25; export HOME=/home/box; source envoc.sh c
pkill -f "port 4701" ; sleep 1
export NPM_CONFIG_REGISTRY=http://127.0.0.1:4873/ npm_config_registry=http://127.0.0.1:4873/ BUN_CONFIG_REGISTRY=http://127.0.0.1:4873/
OPENCODE_SERVER_PASSWORD=$(cat logs/pw-b.txt) nohup opencode serve --hostname 127.0.0.1 --port 4701 --print-logs --log-level info >> logs/serve-c.log 2>&1 &
sleep 8
