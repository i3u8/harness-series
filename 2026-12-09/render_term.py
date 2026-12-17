#!/usr/bin/env python3
"""Render a captured terminal transcript (unchanged text) to PNG via headless Chrome."""
import html, subprocess, sys, tempfile, os
src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(src, encoding="utf8").read().rstrip("\n").split("\n")
body = []
for l in lines:
    e = html.escape(l)
    body.append(f'<span class="p">{e}</span>' if l.startswith("$ ") else e)
cols = max(len(l) for l in lines); cw = 8.45
w = int(min(max(cols * cw + 60, 640), 1500)); import math
per = max(1, int((w - 36) / cw))
h = int(sum(max(1, math.ceil(len(l) / per)) for l in lines) * 20.5 + 110)
doc = f"""<html><head><meta charset="utf-8"><style>
body{{margin:0;background:#0d1117}} .bar{{background:#161b22;color:#8b949e;font:13px sans-serif;padding:9px 14px;border-bottom:1px solid #30363d}}
.bar i{{display:inline-block;width:11px;height:11px;border-radius:6px;margin-right:6px;vertical-align:-1px}}
pre{{margin:0;padding:14px 18px;color:#c9d1d9;font:14px/20.5px 'DejaVu Sans Mono',monospace;white-space:pre-wrap;word-break:break-all}} .p{{color:#7ee787}}
</style></head><body><div class="bar"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i>&nbsp;{html.escape(title)}</div><pre>{chr(10).join(body)}</pre></body></html>"""
f = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False); f.write(doc); f.close()
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
    f"--window-size={w},{h}", f"--screenshot={os.path.abspath(out)}", "file://" + f.name], check=True, capture_output=True)
print(out, w, h)
