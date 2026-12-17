#!/usr/bin/env python3
"""Print an OpenCode session's message timeline from its SQLite store: type, ms since first message, and compaction status."""
import sqlite3, json, sys
db, sid = sys.argv[1], sys.argv[2]
c = sqlite3.connect(db)
rows = list(c.execute("select type, time_created, data from session_message where session_id=? order by seq", (sid,)))
t0 = rows[0][1]
for typ, t, data in rows:
    d = json.loads(data)
    extra = ""
    if typ == "user":
        extra = d.get("text", "").split("\n")[0][:46]
    elif typ == "compaction":
        extra = f"reason={d.get('reason')} status={d.get('status')} summary={len(d.get('summary') or '')} chars"
    elif typ == "assistant":
        tm = d.get("time", {})
        extra = f"first token +{(tm.get('firstToken', t) - t)/1000:.1f}s after start"
    print(f"{(t - t0)/1000:8.2f}s  {typ:<10} {extra}")
