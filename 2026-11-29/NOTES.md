# Agent Harness #4 — Claude Code 2.1.332 (2026-11-29)
slug: claude-code-2-1-332-mcp-skills-pre-skill-shell-hook
evidence:
- logs/guard-a.jsonl            PreSkillShellCommand stdin (TUI, user + claude invoked, /where legacy cmd)
- logs/req-a-and-b-mixed.jsonl  mock-recorded request bodies, 2.1.332 (session a) + 2.1.330 (session b)
- logs/req-a.jsonl              same + MCP prompt invocation
- logs/req-p.jsonl, logs/modes-*.jsonl   -p mode matrix (jsondeny/ask/fail/stop)
- logs/debug-a.log              2.1.332 debug log (hook timing, skill loading)
- logs/req-big.jsonl, out-big-*.json     50k truncation test
- sb/a/home/mcp.log, sb/b/home/mcp.log   MCP JSON-RPC log (no skills/list)
- logs/oc-mcp-off.log / oc-mcp-on.log    OpenCode 2.4.2 without/with OPENCODE_FLAGS=mcp_skills
- shots/*.png, *.txt, *.ansi    screenshots and transcripts; svg/gen.py figures
- refs/                         release notes, docs, binary strings
