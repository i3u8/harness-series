#!/usr/bin/env python3
"""Chat Completions logs: system message position, tools, cache_control, append-only check."""
import json, sys, glob, os, hashlib
d = sys.argv[1]; title = sys.argv[2] if len(sys.argv) > 2 else d
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
C = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
fs = sorted((f for f in glob.glob(d + "/*.json") if not f.endswith(".meta.json") and "GET" not in f), key=lambda f: int(os.path.basename(f).split("-")[0]))
print(f"# {title}")
prev = None
for f in fs:
    b = json.load(open(f)); msgs = b.get("messages", [])
    if not b.get("tools"): 
        print(f"{os.path.basename(f)[:3]} (side request without tools, {len(msgs)} msgs, first role {msgs[0]['role'] if msgs else '-'})"); continue
    sysm = [i for i, m in enumerate(msgs) if m["role"] == "system"]
    st = C(msgs[sysm[0]]["content"]) if sysm else ""
    cc = [f"messages[{i}]" for i, m in enumerate(msgs) if "cache_control" in C(m)]
    rel = ""
    if prev:
        k = 0
        while k < min(len(prev), len(msgs)) and C(prev[k]) == C(msgs[k]): k += 1
        rel = "append-only" if k == len(prev) else f"diverges at messages[{k}]"
    print(f"{os.path.basename(f)[:3]} system@messages{sysm} sys#{H(st)} ({len(st)} ch) tools={len(b['tools'])} tools#{H(C(b['tools']))} msgs={len(msgs)} cache_control={cc or '-'} {rel}")
    prev = msgs
