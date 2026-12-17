#!/usr/bin/env python3
"""Analyze logged OpenAI Responses request bodies: where the system prompt lives, whether the
prefix is byte-stable step to step. Usage: analyze_responses.py <logdir> [--main-only]"""
import json, sys, glob, hashlib, os
d = sys.argv[1]
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:12]
def canon(x): return json.dumps(x, ensure_ascii=False, sort_keys=False, separators=(",", ":"))
files = sorted(f for f in glob.glob(os.path.join(d, "*.json")) if not f.endswith(".meta.json") and "GET" not in f)
reqs = []
for f in files:
    b = json.load(open(f)); n = os.path.basename(f)[:3]
    path = json.load(open(f.replace(".json", ".meta.json")))["path"]
    if not b.get("tools") and "compact" not in path: continue  # skip title-generation requests
    inp = b.get("input") or []
    sysloc, sysh, syslen = "-", "-", 0
    if "instructions" in b:
        sysloc, sysh, syslen = "instructions", H(b["instructions"]), len(b["instructions"])
    lead = [i for i, it in enumerate(inp) if it.get("role") in ("developer", "system")]
    if lead and lead[0] <= 1:
        it = inp[lead[0]]; c = it["content"] if isinstance(it["content"], str) else canon(it["content"])
        sysloc = (sysloc + "+" if sysloc != "-" else "") + f"input[{lead[0]}].{it['role']}"
        sysh, syslen = H(c), len(c)
    # model-side prompt order (approximation): tools, instructions, input items
    segs = [("tools", canon(b.get("tools"))), ("instructions", b.get("instructions", ""))] + [(f"input[{i}]", canon(it)) for i, it in enumerate(inp)]
    reqs.append(dict(n=n, path=path, sysloc=sysloc, sysh=sysh, syslen=syslen, toolsh=H(canon(b.get("tools"))), ntools=len(b.get("tools") or []), ninput=len(inp), segs=segs, body=b))
print(f"{'req':4} {'path':22} {'system prompt at':24} {'chars':>6} {'sys sha':12} {'tools sha':12} {'#in':>3}  prefix vs previous step")
prev = None
for r in reqs:
    cmp = ""
    if prev:
        same = 0; firstdiff = None
        for (a, x), (b2, y) in zip(prev["segs"], r["segs"]):
            if a == b2 and x == y: same += 1
            else: firstdiff = a; break
        flat_prev = "".join(x for _, x in prev["segs"]); flat = "".join(x for _, x in r["segs"])
        lcp = 0
        for c1, c2 in zip(flat_prev, flat):
            if c1 != c2: break
            lcp += 1
        cmp = f"{same}/{len(prev['segs'])} segs equal, LCP {lcp}/{len(flat_prev)} chars" + (f", first diff {firstdiff}" if firstdiff and same < len(prev['segs']) else "")
    print(f"{r['n']:4} {r['path'][-22:]:22} {r['sysloc']:24} {r['syslen']:>6} {r['sysh']:12} {r['toolsh']:12} {r['ninput']:>3}  {cmp}")
    prev = r
