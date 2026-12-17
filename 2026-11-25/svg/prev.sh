for f in "$@"; do
b=${f%.svg}; printf '<html><head><meta charset="utf-8"></head><body style="margin:0;background:#fff;color:#111;font-family:Noto Sans CJK SC,sans-serif;width:700px">%s</body></html>' "$(cat $f)" > /tmp/$b.html
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=700,560 --screenshot=$PWD/$b.png file:///tmp/$b.html >/dev/null 2>&1
done
