#!/usr/bin/env python3
"""Print the events/* traffic of an MCP log, one compact line per message."""
import json, sys
seen = 0
for line in open(sys.argv[1]):
    t, d, raw = line.split(" ", 2); m = json.loads(raw)
    meth = m.get("method") or ("result" if "result" in m else "")
    if not (meth.startswith("events/") or meth.startswith("notifications/events/") or (d == "<-" and "events" in (m.get("result") or {}))): continue
    p = dict(m.get("params") or m.get("result") or {})
    p.pop("_meta", None) if meth.startswith("events/") else None
    if "events" in p: p = {"events": [e["name"] + " delivery=" + ",".join(e["delivery"]) for e in p["events"]]}
    if meth.startswith("notifications/events/"): p["_meta"] = {"subscriptionId": m["params"]["_meta"]["io.modelcontextprotocol/subscriptionId"]}
    print(t, "client→server" if d == "->" else "server→client", meth if meth != "result" else "events/list result", json.dumps(p, ensure_ascii=False))
    seen += 1
    if seen >= int(sys.argv[2]): break
