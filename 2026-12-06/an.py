#!/usr/bin/env python3
"""an.py <tag>... : one line per /responses request: UA, reasoning, stream_options, exclude headers, tools, approval + permission text"""
import json, sys, glob, re, os
B = os.path.dirname(os.path.abspath(__file__))
for tag in sys.argv[1:]:
    for f in sorted(glob.glob(f"{B}/logs/req/{tag}/*responses.json")):
        b = json.load(open(f)); m = json.load(open(f.replace(".json", ".meta.json")))
        h = {k.lower(): v for k, v in m["headers"].items()}
        dev = json.dumps(b.get("input"))
        ap = re.findall(r"approval[_ ]policy[^\\]{0,80}", dev)
        apm = re.search(r"Approval policy is currently ([a-z\-]+)", dev)
        apv = apm.group(1) if apm else ("on-request(escalation section)" if "# Escalation Requests" in dev else "?")
        sbm = re.search(r"`sandbox_mode` is `([a-z\-]+)`", dev)
        perm = re.findall(r'<entry access=\\"(write|read|deny)\\"><(?:path|special)>([^<]+)<', dev)
        writes = [p for a, p in perm if a == "write"]
        print(f"{tag}/{os.path.basename(f)[:3]} ua={h.get('user-agent','').split(' ')[0]} reasoning={json.dumps(b.get('reasoning'))} "
              f"stream_options={json.dumps(b.get('stream_options'))} include={b.get('include')} "
              f"x-codex-exclude={h.get('x-codex-exclude')!r} x-codex-exclude-stream-fields={h.get('x-codex-exclude-stream-fields')!r} "
              f"tools={len(b.get('tools') or [])} approval={apv} sandbox_mode={sbm.group(1) if sbm else '?'} writes={writes}")
