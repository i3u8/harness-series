#!/usr/bin/env python3
"""Anthropic Messages logs: system blocks, tools, cache_control breakpoints, prefix stability."""
import json, sys, glob, os, hashlib
d = sys.argv[1]; title = sys.argv[2] if len(sys.argv) > 2 else d
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
C = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
def strip_cc(x):
    # cache_control markers are not prompt tokens; a plain string content equals one text block
    if isinstance(x, dict) and isinstance(x.get("content"), str) and "role" in x:
        x = dict(x, content=[{"type": "text", "text": x["content"]}])
    if isinstance(x, dict): return {k: strip_cc(v) for k, v in x.items() if k != "cache_control"}
    if isinstance(x, list): return [strip_cc(v) for v in x]
    return x
fs = sorted((f for f in glob.glob(d + "/*.json") if not f.endswith(".meta.json") and "GET" not in f and "count_tokens" not in f),
            key=lambda f: int(os.path.basename(f).split("-")[0]))
print(f"# {title}")
prev = None
for f in fs:
    b = json.load(open(f))
    if len(b.get("tools") or []) <= 3: continue
    sysb = b.get("system"); sysb = [{"type": "text", "text": sysb}] if isinstance(sysb, str) else (sysb or [])
    bps = []
    for i, s in enumerate(sysb):
        if "cache_control" in s: bps.append(f"system[{i}]{s['cache_control']}")
    for i, t in enumerate(b.get("tools") or []):
        if "cache_control" in t: bps.append(f"tools[{i}]")
    for mi, m in enumerate(b.get("messages") or []):
        if isinstance(m.get("content"), list):
            for bi, blk in enumerate(m["content"]):
                if "cache_control" in blk: bps.append(f"messages[{mi}].content[{bi}]{blk['cache_control']}")
    syslen = [len(s.get("text", "")) for s in sysb]
    # Anthropic prompt order: tools, system, messages
    segs = [C(strip_cc(b.get("tools"))), C(strip_cc(sysb))] + [C(strip_cc(m)) for m in b.get("messages", [])]
    flat = "".join(segs)
    rel = ""
    if prev:
        lcp = 0
        for a, c in zip(prev, flat):
            if a != c: break
            lcp += 1
        rel = f"LCP {lcp}/{len(prev)}" + (" (prev is prefix)" if lcp == len(prev) else "")
    print(f"{os.path.basename(f)[:3]} model={b.get('model')} system blocks={syslen} sys#{H(C(strip_cc(sysb)))} tools={len(b['tools'])} tools#{H(C(strip_cc(b['tools'])))} msgs={len(b['messages'])} {rel}")
    print(f"     cache_control at: {', '.join(bps)}")
    prev = flat
