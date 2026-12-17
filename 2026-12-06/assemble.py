#!/usr/bin/env python3
"""assemble drafts -> site: replace {{SVG:name}} with inline <figure><svg/></figure>"""
import re, os
B = os.path.dirname(os.path.abspath(__file__)); SITE = "/workspace/redreamality.github.io/src/content"
SLUG = "codex-cli-0-174-exec-approvals-sandbox-reasoning-summaries"
for lang in ("cn", "en", "ja"):
    s = open(f"{B}/draft/{lang}.md").read()
    s = re.sub(r"\{\{SVG:(\w+)\}\}", lambda m: '<figure class="not-prose my-6">' + open(f"{B}/svg/{m.group(1)}-{lang}.svg").read() + "</figure>", s)
    assert "{{" not in s
    open(f"{SITE}/blog-{lang}/{SLUG}.md", "w").write(s); print(lang, len(s))
