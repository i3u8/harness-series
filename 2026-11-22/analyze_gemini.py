#!/usr/bin/env python3
"""Gemini generateContent logs: systemInstruction, tools, contents append-only check, cachedContent use."""
import json, sys, glob, os, hashlib
d = sys.argv[1]; title = sys.argv[2] if len(sys.argv) > 2 else d
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
C = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
fs = sorted((f for f in glob.glob(d + "/*.json") if not f.endswith(".meta.json")), key=lambda f: int(os.path.basename(f).split("-")[0]))
print(f"# {title}")
print(f"{'req':4}{'model':34}{'sys chars':>10} {'sys sha':11}{'tools chars':>12} {'contents':>8}  cachedContent  vs previous main request")
prev = None
for f in fs:
    b = json.load(open(f)); p = json.load(open(f.replace(".json", ".meta.json")))["path"].split("?")[0]
    model = p.split("/models/")[-1].split(":")[0]
    si = C(b.get("systemInstruction")); tl = C(b.get("tools")) if b.get("tools") else ""
    rel = ""
    if b.get("tools"):
        if prev:
            same = prev["si"] == si and prev["tl"] == tl and b["contents"][:len(prev["c"])] == prev["c"]
            rel = "append-only" if same else "changed"
        prev = {"si": si, "tl": tl, "c": b["contents"]}
    else:
        rel = "(router call, no tools)"
    print(f"{os.path.basename(f)[:3]:4}{model:34}{len(si):>10} {H(si):11}{len(tl):>12} {len(b.get('contents', [])):>8}  {str('cachedContent' in b):13}  {rel}")
