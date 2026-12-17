#!/usr/bin/env python3
"""Per-request prompt layout for OpenAI Responses logs. Prints where the system prompt and tools sit,
and whether each step's prompt prefix is byte-identical to the previous step's.
Prompt is modelled as: top-level tools, then `instructions`, then `input` items in order."""
import json, sys, glob, os, hashlib
args = [a for a in sys.argv[1:] if not a.startswith("--")]
d = args[0]; title = args[1] if len(args) > 1 else d
H = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
NOID = "--strip-ids" in sys.argv
def _strip(x):
    if NOID and isinstance(x, dict): return {k: _strip(v) for k, v in x.items() if k != "id"}
    if NOID and isinstance(x, list): return [_strip(v) for v in x]
    return x
C = lambda x: json.dumps(_strip(x), ensure_ascii=False, separators=(",", ":"))
fs = sorted((f for f in glob.glob(d + "/*.json") if not f.endswith(".meta.json") and "GET" not in f),
            key=lambda f: int(os.path.basename(f).split("-")[0]))
print(f"# {title}")
rows, prev = [], None
for f in fs:
    b = json.load(open(f)); meta = json.load(open(f.replace(".json", ".meta.json")))
    inp = b.get("input") or []
    if isinstance(inp, str): inp = [{"role": "user", "content": inp}]
    has_tools = bool(b.get("tools")) or any(i.get("type") == "additional_tools" for i in inp)
    if not has_tools: continue  # title / summary side requests without tools
    sysidx = next((k for k, i in enumerate(inp) if i.get("type", "message") == "message" and i.get("role") in ("developer", "system")), None)
    if "instructions" in b: sysloc, systext = "instructions", b["instructions"]
    elif sysidx is not None:
        sysloc = f"input[{sysidx}] {inp[sysidx]['role']}"; c = inp[sysidx]["content"]; systext = c if isinstance(c, str) else C(c)
    else: sysloc, systext = "-", ""
    at = [k for k, i in enumerate(inp) if i.get("type") == "additional_tools"]
    toolloc = f"input[{at[0]}] additional_tools" if at else ("tools" if b.get("tools") else "-")
    toolsjson = C(inp[at[0]]["tools"]) if at else C(b.get("tools"))
    segs = [C(b.get("tools")), b.get("instructions", "")] + [C(i) for i in inp]
    flat = "".join(segs)
    rel = ""
    if prev:
        pinp, pflat = prev
        k = 0
        while k < min(len(pinp), len(inp)) and C(pinp[k]) == C(inp[k]): k += 1
        lcp = 0
        for a, c in zip(pflat, flat):
            if a != c: break
            lcp += 1
        rel = ("append-only" if k == len(pinp) else f"diverges at input[{k}]") + f"  LCP {lcp}/{len(pflat)}"
    tail = inp[-1].get("type") if inp[-1].get("type") != "message" else inp[-1].get("role", "")
    if prev is None:
        print(f"system prompt: {len(systext)} chars sha {H(systext)} | tools: {len(toolsjson)} chars sha {H(toolsjson)}")
        print(f"{'req':4}{'system prompt at':20}{'tools at':26}{'sys sha':12}{'items':>5}  {'last item':22}vs previous step")
    print(f"{os.path.basename(f)[:3]:4}{sysloc:20}{toolloc:26}{H(systext):12}{len(inp):>5}  {tail[:21]:22}{rel}")
    prev = (inp, flat)
