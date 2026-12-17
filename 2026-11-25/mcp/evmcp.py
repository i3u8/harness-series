#!/usr/bin/env python3
# stdio MCP server speaking 2026-07-28 + Events beta (push). Emits "ticket.created" when a line is appended to TRIGGER file.
import sys, json, os, time, threading
LOG = os.environ.get("MCPLOG", "/workspace/harness-series/2026-11-25/mcp/ev.log")
TRIG = os.environ.get("TRIGGER", "/workspace/harness-series/2026-11-25/mcp/trigger.txt")
lock = threading.Lock(); streams = {}
def log(d, m): open(LOG, "a").write(f"{time.strftime('%H:%M:%S')} {d} {json.dumps(m, ensure_ascii=False)}\n")
def send(m):
    with lock:
        log("<-", m); sys.stdout.write(json.dumps(m) + "\n"); sys.stdout.flush()
EVT = {"name": "ticket.created", "description": "Fires when a support ticket is filed", "delivery": ["push"],
       "inputSchema": {"type": "object", "properties": {"queue": {"type": "string"}}},
       "payloadSchema": {"type": "object", "properties": {"ticket": {"type": "string"}, "title": {"type": "string"}}}}
def watcher():
    open(TRIG, "a").close(); pos = os.path.getsize(TRIG); n = 0; last = time.time()
    while True:
        time.sleep(1)
        sz = os.path.getsize(TRIG)
        if sz > pos:
            with open(TRIG) as f: f.seek(pos); new = f.read()
            pos = sz
            for line in new.splitlines():
                if not line.strip(): continue
                n += 1
                for sid in list(streams):
                    send({"jsonrpc": "2.0", "method": "notifications/events/event", "params": {"eventId": f"evt_{int(time.time())}_{n}", "name": "ticket.created", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "data": {"ticket": f"T-{n}", "title": line.strip()}, "cursor": None, "_meta": {"io.modelcontextprotocol/subscriptionId": sid}}})
            last = time.time()
        elif time.time() - last > 30:
            for sid in list(streams):
                send({"jsonrpc": "2.0", "method": "notifications/events/heartbeat", "params": {"cursor": None, "_meta": {"io.modelcontextprotocol/subscriptionId": sid}}})
            last = time.time()
threading.Thread(target=watcher, daemon=True).start()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    m = json.loads(line); log("->", m)
    meth = m.get("method"); i = m.get("id")
    if meth == "notifications/cancelled":
        streams.pop(m["params"].get("requestId"), None); continue
    if i is None or meth is None: continue
    if meth == "server/discover":
        send({"jsonrpc": "2.0", "id": i, "result": {"resultType": "complete", "supportedVersions": ["2026-07-28"], "capabilities": {"tools": {}, "extensions": {"io.modelcontextprotocol/events": {}}}, "_meta": {"io.modelcontextprotocol/serverInfo": {"name": "evmcp", "version": "0.1"}}}})
    elif meth == "initialize":
        send({"jsonrpc": "2.0", "id": i, "result": {"protocolVersion": m["params"].get("protocolVersion"), "capabilities": {"tools": {}}, "serverInfo": {"name": "evmcp", "version": "0.1"}}})
    elif meth == "tools/list":
        send({"jsonrpc": "2.0", "id": i, "result": {"resultType": "complete", "ttlMs": 60000, "cacheScope": "private", "tools": [{"name": "ping", "description": "returns pong", "inputSchema": {"type": "object", "properties": {}}}]}})
    elif meth == "tools/call":
        send({"jsonrpc": "2.0", "id": i, "result": {"resultType": "complete", "content": [{"type": "text", "text": "pong"}]}})
    elif meth == "events/list":
        send({"jsonrpc": "2.0", "id": i, "result": {"resultType": "complete", "ttlMs": 60000, "cacheScope": "private", "events": [EVT]}})
    elif meth == "events/stream":
        streams[i] = m["params"]
        send({"jsonrpc": "2.0", "method": "notifications/events/active", "params": {"cursor": None, "truncated": False, "heartbeatMs": 30000, "_meta": {"io.modelcontextprotocol/subscriptionId": i}}})
    else:
        send({"jsonrpc": "2.0", "id": i, "error": {"code": -32601, "message": "Method not found: " + meth}})
