#!/usr/bin/env python3
"""assemble drafts -> site worktree: replace {{SVG:name}} with inline <figure><svg/></figure>; copy webp assets
usage: python3 assemble.py [site_root]   (default: ./wt, the clean worktree)"""
import re, os, sys, shutil
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, "wt")
SLUG = "codex-cli-0-177-config-flag-cloud-removal-plugin-hooks"
for lang in ("cn", "en", "ja"):
    s = open(f"{B}/draft/{lang}.md").read()
    s = re.sub(r"\{\{SVG:(\w+)\}\}", lambda m: '<figure class="not-prose my-6">' + open(f"{B}/svg/{m.group(1)}-{lang}.svg").read() + "</figure>", s)
    assert "{{" not in s
    open(f"{ROOT}/src/content/blog-{lang}/{SLUG}.md", "w").write(s); print(lang, len(s))
A = f"{ROOT}/public/assets/{SLUG}"; os.makedirs(A, exist_ok=True)
MAP = {"config-flag-legacy-keys": "config-flag-legacy-keys", "cloud-apply-removed": "cloud-apply-removed",
       "default-reviewer-exec": "default-reviewer-exec", "resume-keeps-reviewer": "resume-keeps-reviewer",
       "tui-approve-for-me-new": "tui-approve-for-me-new", "tui-hooks-prompt": "tui-hooks-prompt",
       "tui-hooks-review": "tui-hooks-review", "plugin-hooks-trust": "plugin-hooks-trust", "hook-deny-output": "hook-deny-output"}
for src, dst in MAP.items():
    im = Image.open(f"{B}/shots/png/{src}.png").convert("RGB")
    im.save(f"{A}/{dst}.webp", "WEBP", quality=88, method=6)
    print(dst, os.path.getsize(f"{A}/{dst}.webp"))
