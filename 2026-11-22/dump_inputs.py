import json,sys,glob,os
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    if f.endswith(".meta.json") or "GET" in f: continue
    b=json.load(open(f)); m=json.load(open(f.replace(".json",".meta.json")))
    print("==",os.path.basename(f), m["path"], "instructions=%s"%("instructions" in b), "tools=%d"%len(b.get("tools") or []))
    for i,it in enumerate(b.get("input",[])):
        c=it.get("content", it.get("output", it.get("encrypted_content","")))
        print("   %d %-22s %-9s %s"%(i,it.get("type"),it.get("role") or "",json.dumps(c, ensure_ascii=False)[:110]))
