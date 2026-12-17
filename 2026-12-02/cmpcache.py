#!/usr/bin/env python3
"""Compare consecutive request bodies: top-level config fields, cache_control positions, and longest common prefix
of the canonical request (system + tools + top-level config + messages, the order Anthropic caches)."""
import json, sys
def canon(b):
    return json.dumps({"tools": b.get("tools"), "system": b.get("system"),
        "top": {k: b.get(k) for k in ("thinking", "output_config", "betas")},
        "messages": b.get("messages")}, ensure_ascii=False, sort_keys=False)
def cc_positions(b):
    pos = []
    for i, t in enumerate(b.get("tools", []) or []):
        if "cache_control" in t: pos.append(f"tools[{i}]")
    for i, s in enumerate(b.get("system", []) or []):
        if "cache_control" in s: pos.append(f"system[{i}]")
    for i, m in enumerate(b.get("messages", [])):
        c = m.get("content")
        if isinstance(c, list):
            for j, x in enumerate(c):
                if isinstance(x, dict) and "cache_control" in x: pos.append(f"messages[{i}].content[{j}]")
    return pos
rows = [json.loads(l) for l in open(sys.argv[1])]
bodies = [r["body"] for r in rows if "messages" in r.get("body", {})]
for i, b in enumerate(bodies):
    sysmsgs = [(k, m.get("output_config")) for k, m in enumerate(b["messages"]) if m.get("role") == "system"]
    hb = rows[i]["headers"].get("anthropic-beta") or rows[i]["headers"].get("Anthropic-Beta")
    print(f"req{i+1}: messages={len(b['messages'])} thinking={json.dumps(b.get('thinking'))} output_config={json.dumps(b.get('output_config'))}")
    print(f"       mid-conversation system msgs={sysmsgs}")
    print(f"       anthropic-beta={hb}")
    print(f"       cache_control at {cc_positions(b)}")
def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k != "cache_control"}
    if isinstance(o, list): return [strip(x) for x in o]
    return o
if len(bodies) >= 2:
    a0, b0 = strip(bodies[0]), strip(bodies[1])
    same_top = {k: (a0.get(k) == b0.get(k)) for k in ("tools", "system", "thinking", "output_config")}
    m1, m2 = a0["messages"], b0["messages"]
    print("unchanged (ignoring moving cache_control):", same_top, "| req1.messages is prefix of req2.messages:", m2[:len(m1)] == m1)
    if b0.get("tools") != a0.get("tools"): print("  tools req1:", [t["name"] for t in a0.get("tools", [])], "req2:", [t.get("name", t.get("type")) for t in b0.get("tools", [])])
    added = [json.dumps(m)[:220] for m in m2[len(m1):]] if m2[:len(m1)] == m1 else []
    for x in added: print("  appended:", x)
    a, c = canon(bodies[0]), canon(bodies[1])
    n = 0
    while n < min(len(a), len(c)) and a[n] == c[n]: n += 1
    print(f"common prefix req1->req2: {n} of {len(a)} chars of req1 ({100*n/len(a):.1f}%)")
    print("  first divergence at:", repr(a[max(0,n-60):n+40]))
