#!/usr/bin/env python3
"""Render a tmux `capture-pane -e -p` dump (ANSI SGR, truecolor) to PNG via headless Chrome."""
import html, re, sys, subprocess, tempfile, os
src, out = sys.argv[1], sys.argv[2]
title = sys.argv[3] if len(sys.argv) > 3 else ""
data = open(src, encoding="utf8").read().rstrip("\n")
P256 = None
def c256(n):
    base = [(0,0,0),(205,49,49),(13,188,121),(229,229,16),(36,114,200),(188,63,188),(17,168,205),(229,229,229),(102,102,102),(241,76,76),(35,209,139),(245,245,67),(59,142,234),(214,112,214),(41,184,219),(255,255,255)]
    if n < 16: return base[n]
    if n < 232:
        n -= 16; v = [0,95,135,175,215,255]; return (v[n//36], v[(n//6)%6], v[n%6])
    g = 8 + (n-232)*10; return (g,g,g)
DEF_FG, DEF_BG = (201,209,217), (13,17,23)
lines_html = []
for line in data.split("\n"):
    fg = bg = None; bold = dim = ital = und = rev = False; buf = []; out_parts = []
    def flush():
        if not buf: return
        f, b = (bg, fg) if rev else (fg, bg)
        st = []
        if f: st.append("color:rgb(%d,%d,%d)" % f)
        elif rev: st.append("color:rgb(%d,%d,%d)" % DEF_BG)
        if b: st.append("background:rgb(%d,%d,%d)" % b)
        elif rev: st.append("background:rgb(%d,%d,%d)" % DEF_FG)
        if bold: st.append("font-weight:bold")
        if dim: st.append("opacity:.6")
        if ital: st.append("font-style:italic")
        if und: st.append("text-decoration:underline")
        out_parts.append('<span style="%s">%s</span>' % (";".join(st), html.escape("".join(buf)))); buf.clear()
    for tok in re.split(r"(\x1b\[[0-9;:]*m)", line):
        if tok.startswith("\x1b["):
            flush(); ps = [p for p in re.split(r"[;:]", tok[2:-1])]; ps = [int(p) if p else 0 for p in ps] or [0]
            i = 0
            while i < len(ps):
                p = ps[i]
                if p == 0: fg = bg = None; bold = dim = ital = und = rev = False
                elif p == 1: bold = True
                elif p == 2: dim = True
                elif p == 3: ital = True
                elif p == 4: und = True
                elif p == 7: rev = True
                elif p == 22: bold = dim = False
                elif p == 23: ital = False
                elif p == 24: und = False
                elif p == 27: rev = False
                elif 30 <= p <= 37: fg = c256(p-30)
                elif 90 <= p <= 97: fg = c256(p-90+8)
                elif 40 <= p <= 47: bg = c256(p-40)
                elif 100 <= p <= 107: bg = c256(p-100+8)
                elif p == 39: fg = None
                elif p == 49: bg = None
                elif p in (38, 48):
                    if i+1 < len(ps) and ps[i+1] == 2: col = tuple(ps[i+2:i+5]); i += 4
                    elif i+1 < len(ps) and ps[i+1] == 5: col = c256(ps[i+2]); i += 2
                    else: col = None
                    if p == 38: fg = col
                    else: bg = col
                i += 1
        else:
            tok = re.sub(r"\x1b\[[0-9;?]*[A-Za-ln-z]", "", tok)
            buf.append(tok)
    flush(); lines_html.append("".join(out_parts))
cols = max(len(re.sub(r"\x1b\[[0-9;:]*m", "", l)) for l in data.split("\n")); cw = 8.43
w = int(cols * cw + 40); h = int(len(lines_html) * 18 + 30 + (38 if title else 0))
bar = f'<div class="bar"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i><i style="background:#27c93f"></i>&nbsp;{html.escape(title)}</div>' if title else ""
doc = f"""<html><head><meta charset="utf-8"><style>
body{{margin:0;background:rgb{DEF_BG}}} .bar{{background:#161b22;color:#8b949e;font:13px sans-serif;padding:9px 14px;border-bottom:1px solid #30363d}}
.bar i{{display:inline-block;width:11px;height:11px;border-radius:6px;margin-right:6px;vertical-align:-1px}}
pre{{margin:0;padding:14px 20px;color:rgb{DEF_FG};font:14px/18px 'DejaVu Sans Mono',monospace;white-space:pre}}
</style></head><body>{bar}<pre>{chr(10).join(lines_html)}</pre></body></html>"""
f = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False); f.write(doc); f.close()
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}", f"--screenshot={os.path.abspath(out)}", "file://" + f.name], check=True, capture_output=True)
print(out, w, h)
