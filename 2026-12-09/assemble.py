import re,pathlib
W=pathlib.Path('/workspace/harness-series/2026-12-09'); R=pathlib.Path('/workspace/redreamality.github.io')
SLUG='hermes-agent-1-0-unattended-guard-subagents-mcp'
for lang in ['cn','en','ja']:
    t=(W/f'draft/{lang}.md').read_text()
    def rep(m):
        svg=(W/f'svg/{m.group(1)}-{lang}.svg').read_text().strip()
        svg=re.sub(r'<\?xml[^>]*\?>','',svg).strip()
        return '<figure class="not-prose my-6">\n'+svg+'\n</figure>'
    t=re.sub(r'\{\{SVG:(\w+)\}\}',rep,t)
    assert '{{' not in t
    (R/f'src/content/blog-{lang}/{SLUG}.md').write_text(t)
    print(lang,len(t))
