#!/usr/bin/env python3
"""List, per OpenCode session, the working directory and the instruction files injected into the system prompt."""
import sqlite3, json, re, sys
db = sys.argv[1]
c = sqlite3.connect(db)
blob = dict(c.execute("select hash, value from instruction_blob"))
for sid, cur in c.execute("select session_id, current_values from instruction_state order by rowid"):
    cur = json.loads(cur)
    env = json.loads(blob.get(cur.get("core/env", ""), '""')) if "core/env" in cur else ""
    wd = ""
    for k, h in cur.items():
        v = blob.get(h, "")
        m = re.search(r"Working directory: (\S+)", v)
        if m: wd = m.group(1).replace("\\n", "")
    inst = cur.get("core/instructions")
    paths = [e["path"] for e in json.loads(json.loads(json.dumps(blob[inst])))] if inst else []
    print(f"{wd.split('/')[-1]:<8} -> {', '.join(p.replace('/workspace/harness-series/2026-11-18/','') for p in paths) or '(no instruction file)'}")
