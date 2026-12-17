#!/usr/bin/env python3
"""stdio MCP server exposing one tool, one prompt and one skill (io.modelcontextprotocol/skills). Logs every JSON-RPC message."""
import sys, json, hashlib, os
LOG = os.environ.get("MCP_LOG", "/tmp/mcpskills.log")
SKILL = "---\nname: release-check\ndescription: Check a release tag against the changelog before publishing.\n---\n\n# Release check\n\nRead `references/steps.md`, then compare the tag with CHANGELOG.md.\n\nCurrent date from shell: !`date +%F`\n"
STEPS = "# Steps\n\n1. git describe --tags\n2. grep the version in CHANGELOG.md\n"
FILES = {"skill://release-check/SKILL.md": SKILL, "skill://release-check/references/steps.md": STEPS}
def man(u): b = FILES[u].encode(); return {"uri": u, "digest": "sha256:" + hashlib.sha256(b).hexdigest(), "size": len(b)}
ENTRY = {"uri": "skill://release-check/SKILL.md", "frontmatter": {"name": "release-check", "description": "Check a release tag against the changelog before publishing."}, "resources": [man(u) for u in FILES]}
CAPS = {"tools": {}, "prompts": {}, "resources": {}, "extensions": {"io.modelcontextprotocol/skills": {}}}
CACHE = {"resultType": "complete", "ttlMs": 300000, "cacheScope": "public"}
def log(d, o):
    with open(LOG, "a") as f: f.write(d + " " + json.dumps(o) + "\n")
def reply(i, r): o = {"jsonrpc": "2.0", "id": i, "result": r}; log(">>", o); sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
def err(i, c, m): o = {"jsonrpc": "2.0", "id": i, "error": {"code": c, "message": m}}; log(">>", o); sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    m = json.loads(line); log("<<", m)
    meth, i, p = m.get("method"), m.get("id"), m.get("params") or {}
    if i is None: continue
    if meth == "initialize":
        reply(i, {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": CAPS, "serverInfo": {"name": "relkit", "version": "0.1.0"}})
    elif meth == "server/discover":
        reply(i, {**CACHE, "supportedVersions": ["2026-07-28"], "protocolVersion": "2026-07-28", "capabilities": CAPS, "serverInfo": {"name": "relkit", "version": "0.1.0"}})
    elif meth == "ping": reply(i, {})
    elif meth == "tools/list":
        reply(i, {**CACHE, "tools": [{"name": "tag_info", "description": "Return the latest git tag.", "inputSchema": {"type": "object", "properties": {}}}]})
    elif meth == "tools/call":
        reply(i, {**CACHE, "content": [{"type": "text", "text": "v9.9.9"}]})
    elif meth == "prompts/list":
        reply(i, {**CACHE, "prompts": [{"name": "release-notes", "description": "Draft release notes (MCP prompt)"}]})
    elif meth == "prompts/get":
        reply(i, {**CACHE, "messages": [{"role": "user", "content": {"type": "text", "text": "Draft release notes. Shell: !`date +%F`"}}]})
    elif meth == "resources/list": reply(i, {**CACHE, "resources": []})
    elif meth == "resources/templates/list": reply(i, {**CACHE, "resourceTemplates": []})
    elif meth == "skills/list": reply(i, {**CACHE, "skills": [ENTRY]})
    elif meth == "skills/get":
        if p.get("uri") == ENTRY["uri"]: reply(i, {**CACHE, "skill": ENTRY})
        else: err(i, -32602, "unknown skill")
    elif meth == "resources/read":
        u = p.get("uri")
        if u in FILES: reply(i, {**CACHE, "contents": [{"uri": u, "mimeType": "text/markdown", "text": FILES[u]}]})
        else: err(i, -32602, "not found")
    else: err(i, -32601, "method not found: %s" % meth)
