W=/workspace/harness-series/2026-12-09; cd $W/tools
{
echo '$ git clone --depth 1 --branch v1.0.0 https://github.com/NousResearch/hermes-agent.git h100   # and v0.23.6 -> h0236'
echo '$ cd h100 && UV_PROJECT_ENVIRONMENT=$PWD/venv uv sync --frozen --python 3.14 --extra mcp'
for v in h0236 h100; do echo "\$ $v/hermes --version"; (source $W/env.sh $v basic; cd /tmp; timeout 60 $HERMES_BIN --version 2>&1 | grep -v "Could not resolve"); done
echo '$ diff <(h0236/hermes mcp --help) <(h100/hermes mcp --help)   # subcommand list only'
for v in h0236 h100; do (source $W/env.sh $v basic; cd /tmp; echo "  $v: $($HERMES_BIN mcp --help 2>&1 | grep -oE '\{[a-z,]+\}' | head -1)"); done
} 2>&1 | sed "s#$W#\$W#g"
