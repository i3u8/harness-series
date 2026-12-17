cd /workspace/harness-series/2026-12-09/svg
for f in *.svg; do printf '<html><body style="margin:0;background:#fff;color:#111;font-family:sans-serif;width:920px">%s</body></html>' "$(cat $f)" > /tmp/p.html; google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=920,620 --screenshot=$PWD/${f%.svg}.png file:///tmp/p.html >/dev/null 2>&1; done
