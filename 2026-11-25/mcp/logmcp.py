#!/usr/bin/env python3
# minimal stdio MCP server that logs every message; MODE env: modern|legacy
import sys, json, os, time
LOG = os.environ.get("MCPLOG", "/workspace/harness-series/2026-11-25/mcp/mcp.log")
MODE = os.environ.get("MODE", "modern")
def log(d, m): open(LOG, "a").write(f"{time.strftime('%H:%M:%S')} {d} {json.dumps(m, ensure_ascii=False)}\n")
def send(m): log("<-", m); sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    m = json.loads(line); log("->", m)
    if "id" not in m or "method" not in m: continue
    meth = m["method"]; i = m["id"]
    if meth == "initialize":
        pv = m["params"].get("protocolVersion")
        send({"jsonrpc": "2.0", "id": i, "result": {"protocolVersion": pv, "capabilities": {"tools": {}}, "serverInfo": {"name": "logmcp", "version": "0.1"}}})
    elif meth == "tools/list":
        send({"jsonrpc": "2.0", "id": i, "result": {"tools": [{"name": "ping", "description": "returns pong", "inputSchema": {"type": "object", "properties": {}}}]}})
    elif meth == "tools/call":
        send({"jsonrpc": "2.0", "id": i, "result": {"content": [{"type": "text", "text": "pong"}]}})
    elif os.environ.get("IGNORE_UNKNOWN") == "1":
        log("..", {"ignored": meth})
    else:
        send({"jsonrpc": "2.0", "id": i, "error": {"code": -32601, "message": "Method not found: " + meth}})
