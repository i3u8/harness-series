import re,html,sys
t=open(sys.argv[1],errors='ignore').read()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'\s+',' ',t)
for kw in sys.argv[2:]:
    for i,m in enumerate(re.finditer(kw,t)):
        if i>=3: break
        print('['+kw+']',t[max(0,m.start()-250):m.start()+400]); print()
