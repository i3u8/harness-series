#!/usr/bin/env python3
"""Summarize the handshake in a logmcp/evmcp log: method, protocol version, events capability."""
import json, sys
for path in sys.argv[1:]:
    name = path.rsplit("/", 1)[-1].replace(".log", "")
    steps = []; skip = set()
    for line in open(path):
        t, d, raw = line.split(" ", 2)
        m = json.loads(raw)
        if d == "->" and "method" in m:
            meth = m["method"]
            if meth.startswith("notifications/initialized") or meth == "ping":
                skip.add(m.get("id")); continue
            if meth in ("server/discover", "initialize") and any(x.startswith(("server/discover","initialize")) or "] server/discover" in x or "] initialize" in x for x in steps) and not (meth == "initialize" and steps and steps[-1].startswith("✗")): break
            p = m.get("params") or {}
            pv = p.get("protocolVersion") or (p.get("_meta") or {}).get("io.modelcontextprotocol/protocolVersion")
            caps = p.get("capabilities") or (p.get("_meta") or {}).get("io.modelcontextprotocol/clientCapabilities") or {}
            ev = "+events" if "io.modelcontextprotocol/events" in (caps.get("extensions") or {}) else ""
            client = (p.get("clientInfo") or (p.get("_meta") or {}).get("io.modelcontextprotocol/clientInfo") or {}).get("name", "")
            steps.append(f"{meth}" + (f"({pv}{ev})" if pv and meth in ("server/discover","initialize") else ""))
            if client and len(steps) == 1: steps[0] = f"[{client}] " + steps[0]
        elif d == "<-" and "error" in m and m.get("id") not in skip:
            steps.append(f"✗{m['error']['code']}")
        if len(steps) >= 6: break
    print(f"{name:18s} " + " → ".join(steps))
