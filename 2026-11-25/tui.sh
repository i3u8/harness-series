cd /workspace/harness-series/2026-11-25/proj2; source ../envoc.sh b; export OPENCODE_SERVER_PASSWORD=$(cat ../logs/pw-b.txt) COLORTERM=truecolor TERM=xterm-256color
exec opencode --server http://127.0.0.1:4700 "$@"
