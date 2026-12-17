import re,sys
s=open(sys.argv[1]).read().split("---",2)[2]
s=re.sub(r"<figure.*?</figure>","",s,flags=re.S); s=re.sub(r"!\[[^\]]*\]\([^)]*\)","",s); s=re.sub(r"```.*?```","",s,flags=re.S)
if "cn" in sys.argv[1].split("/")[-1] or "blog-cn" in sys.argv[1]: print("汉字", len(re.findall(r"[\u4e00-\u9fff]", s)))
else:
    print("words", len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-\.]*", s)), "CJK", len(re.findall(r"[\u3040-\u30ff\u4e00-\u9fff]", s)))
