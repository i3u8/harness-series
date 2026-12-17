#!/bin/bash
# Build terminal transcripts (real command output) for screenshots.
W=/workspace/harness-series/2026-12-02; cd $W; S=$W/shots
run() { echo "\$ $1"; bash -c "$1" 2>&1; }
{
run "cd tools/p161 && npx pi --version 2>/dev/null && npm_config_update_notifier=false npm ls @earendil-works/pi-coding-agent | tail -2"
run "cd tools/p170 && npx pi --version 2>/dev/null && npm_config_update_notifier=false npm ls @earendil-works/pi-coding-agent | tail -2"
run "cd tools/p161 && npx pi --help 2>/dev/null | grep -c -- --agent-dir; cd ../p170 && npx pi --help 2>/dev/null | grep -- '--agent-dir'"
} > $S/t-install.txt
{
echo "# fresh agent dir each run, interactive pi in tmux, all HTTPS answered by a local proxy (nothing leaves the box)"
run "python3 -c \"import json
for l in open('logs/mitm.jsonl'):
    o=json.loads(l); print(f\\\"{o['case']:<17} {o['host']:<11} {o['request'].rsplit(' ',1)[0]}\\\")\" | grep ^tel"
echo "# tel-161-offline (PI_OFFLINE=1): no requests at all"
run "grep -c . logs/mitm.jsonl; grep -c 'tel-161-offline' logs/mitm.jsonl"
} > $S/t-telemetry.txt
{
echo "# OSC7577_TOKEN=tok-abc123, interactive pi in a pty; reports decoded (argv/cwd are base64 on the wire)"
run "grep -ao \$'\\e]7577;[^\\e]*' logs/pty-osc-170-flags.raw | head -1 | cut -c1-150 | cat -v"
for c in osc-170-flags osc-170-short osc-170-hup osc-170-notoken osc-161-plain; do echo "## $c"; sed 's/pid=[0-9]*  time=[0-9]*  //; s#/workspace/harness-series/2026-12-02#\$W#g' logs/osc-$c.txt | grep -v '^$'; done
} > $S/t-osc.txt
{
echo "# model asks pi's bash tool to run: env | grep -c OSC7577_TOKEN; echo TOKEN_IN_CHILD=\${OSC7577_TOKEN:-absent}"
for c in osc-161-plain osc-161-flags osc-170-plain osc-170-flags osc-170-short; do echo "## $c"; python3 toolres.py logs/req-$c.jsonl; done
} > $S/t-token-child.txt
{
echo "# a terminal resumes the command without pi's environment: PI_CODING_AGENT_DIR unset"
echo "\$ pi -p 'resumed?' --session 01a2344f-1581-...   # 1.6.1 exit hint"
echo "No session found matching '01a2344f-1581-70d1-8c68-42f04bd6dd98'"
echo "\$ pi -p 'resumed?' --agent-dir \$W/sb/osc-170-plain/agent --session 01a2344e-608c-...   # 1.7.0 exit hint"
echo "MOCK-REPLY: ok (8 chars in last user turn)"
run "python3 -c \"import json
for l in open('logs/req-resume.jsonl'):
    o=json.loads(l); print('request', o['n'], 'messages:', [m['role'] for m in o['body']['messages']])\""
} > $S/t-agentdir.txt
{
echo "# proj-nc/AGENTS.md contains AGENTS-MARKER. Session started with -nc (--no-context-files), then resumed"
echo "\$ pi -p first -nc                       # request 1"
echo "\$ pi -p second-noflag --session <id>     # request 2: what the exit hint gives you"
echo "\$ pi -p third-flag --session <id> -nc    # request 3: what OSC 7577 reports"
run "python3 -c \"import json
for l in open('logs/req-nc.jsonl'):
    o=json.loads(l); b=o['body']; print('request', o['n'], 'messages', len(b['messages']), 'AGENTS.md in request:', 'AGENTS-MARKER' in json.dumps(b))\""
} > $S/t-nc.txt
{
echo "# two print-mode turns in one session: --thinking low, then --session <id> --thinking high"
for c in cache-170-plain cache-170-effort cache-170-tools cache-170-toolsoff; do echo "## $c"; python3 cmpcache.py logs/req-$c.jsonl | grep -v "divergence\|anthropic-beta\|cache_control at" | cut -c1-200; done
} > $S/t-cache.txt
{
echo "# custom provider whose baseUrl contains openrouter.ai (local mock); enableInstallTelemetry true/false"
run "python3 -c \"import json,re
for l in open('logs/req-attr.jsonl'):
    o=json.loads(l); h={k.lower():v for k,v in o['headers'].items()}; t=re.search(r'attr-[0-9]+-[a-z]+', json.dumps(o['body']))
    if t and t.group(0).endswith(('true','false')): print(f\\\"{t.group(0):<15}\\\", {k:h[k] for k in ('http-referer','x-openrouter-title') if k in h} or 'no attribution headers')\""
} > $S/t-attr.txt
