#!/usr/bin/env python3
"""assemble drafts -> site worktree: replace {{SVG:name}} with inline <figure><svg/></figure>; copy webp assets
usage: python3 assemble.py [site_root]   (default: /tmp/cc348-wt, the clean worktree)"""
import re, os, sys, shutil
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cc348-wt"
SLUG = "claude-code-2-1-348-rm-home-guard-compact-hooks"
for lang in ("cn", "en", "ja"):
    s = open(f"{B}/draft/{lang}.md").read()
    s = re.sub(r"\{\{SVG:(\w+)\}\}", lambda m: '<figure class="not-prose my-6">' + open(f"{B}/svg/{m.group(1)}-{lang}.svg").read() + "</figure>", s)
    assert "{{" not in s
    open(f"{ROOT}/src/content/blog-{lang}/{SLUG}.md", "w").write(s); print(lang, len(s))
A = f"{ROOT}/public/assets/{SLUG}"; os.makedirs(A, exist_ok=True)
MAP = {k: k for k in ["rm-guard-command-vs-script", "rm-stand-in-on-path", "rm-guard-scripts-348", "rm-guard-temp-config-dir",
       "tui-script-rm-348", "xargs-rm-allow-rule", "compact-continue-instruction", "user-prompt-submit-attachments",
       "managed-hook-warning", "config-restore-from-backup"]}
for src, dst in MAP.items():
    im = Image.open(f"{B}/shots/png/{src}.png").convert("RGB")
    im.save(f"{A}/{dst}.webp", "WEBP", quality=88, method=6)
    print(dst, os.path.getsize(f"{A}/{dst}.webp"))
