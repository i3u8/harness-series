cd /workspace/harness-series/2026-11-25; source envoc.sh ${1:-b}
pkill -f "port ${2:-4700}" ; sleep 1
OPENCODE_SERVER_PASSWORD=$(cat logs/pw-b.txt) nohup opencode serve --hostname 127.0.0.1 --port ${2:-4700} --print-logs --log-level info > logs/serve-${1:-b}.log 2>&1 &
sleep 5
