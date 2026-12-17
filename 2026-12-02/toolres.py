import json,sys
for l in open(sys.argv[1]):
    o=json.loads(l); b=o.get("body",{})
    for m in b.get("messages",[])[-1:]:
        c=m.get("content")
        if isinstance(c,list):
            for x in c:
                if x.get("type")=="tool_result":
                    cc=x.get("content"); print(o["n"], "tool_result:", json.dumps(cc)[:300])
