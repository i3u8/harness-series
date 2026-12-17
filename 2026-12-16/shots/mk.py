#!/usr/bin/env python3
"""Build screenshot transcripts (shots/t-*.txt) from experiment logs. Only shortening: sandbox HOME -> ~, sandbox dir -> <sandbox>,
mock reply prefix 'MOCK: got tool_result' -> 'tool_result', long lines cut with …"""
import re, os, json
W = "/workspace/harness-series/2026-12-16"; S = W + "/shots"
def short(s):
    s = re.sub(r"/workspace/harness-series/2026-12-16/sb/[^/\s']+/home", "~", s)
    s = re.sub(r"/workspace/harness-series/2026-12-16/sb/[^/\s']+", "<sandbox>", s)
    s = s.replace("MOCK: got tool_result", "tool_result")
    return s
def cut(s, n=118): return s if len(s) <= n else s[:n-1] + "…"
def blocks(path):
    out, cur = {}, None
    for l in open(path):
        m = re.match(r"################ (\d+) +#?(\S+)", l)
        if m: cur = (m.group(1), m.group(2)); out[cur] = [l]; continue
        if cur: out[cur].append(l)
    return out

# 1. rm guard: command line vs script/xargs
b346, b348 = blocks(W + "/logs/e1-346.txt"), blocks(W + "/logs/e1-348.txt")
o = ["# claude -p --permission-mode bypassPermissions; the model sends one Bash call; ~ = the test HOME (throwaway)", ""]
for i, label in [("1", None), ("12", None), ("17", None), ("13", None), ("14", None), ("19", None)]:
    for v, b in (("346", b346), ("348", b348)):
        L = b[(v, i)]
        cmd = L[0].split("$ ", 1)[1].rstrip()
        res = [x.rstrip() for x in L[1:] if x.strip() and not x.startswith("[exit")]
        first = short(res[0])
        if first.endswith("Exit code 1") or first.endswith("Exit code 123"): first = first + " · " + short(res[1])
        after = [x for x in res if x.startswith("after:")][0]
        after = "home files: " + ("kept" if "notes.txt=kept" in after else "DELETED")
        if v == "346": o.append("$ " + short(cmd))
        o.append(f"  2.1.{v}  " + cut(first, 104))
        o.append(f"          {after}")
    o.append("")
open(S + "/t-rm-matrix.txt", "w").write("\n".join(o).rstrip() + "\n")

# 2. stand-in on PATH
o = ["# same Bash call on each version: type -a rm; echo $PATH", ""]
for v in ("346", "347", "348"):
    txt = open(W + f"/logs/probe-{v}.txt").read() if os.path.exists(W + f"/logs/probe-{v}.txt") else ""
o_lines = open(W + "/logs/probe.txt").read().splitlines()
o += [cut(short(x).replace("/workspace/harness-series/2026-12-16/tools/", "<tools>/"), 118) for x in o_lines]
o += ["", "$ head -7 ~/.claude/rm-guard/<hash>/rm      # 2.1.348"]
o += [cut(x, 118) for x in open(W + "/refs/rm-stand-in-348.sh").read().splitlines()[:7]]
open(S + "/t-stand-in.txt", "w").write("\n".join(o) + "\n")

# 3. scripts on 2.1.348
bl = {}
cur = None
for l in open(W + "/logs/e2.txt"):
    m = re.match(r"################ (\d+)  (\S+)", l)
    if m: cur = m.groups(); bl[cur] = []; continue
    bl[cur].append(l.rstrip())
o = ["# 2.1.348, bypassPermissions: the model runs a script; the rm is inside it, out of the pre-run check's sight", ""]
for (v, name), L in bl.items():
    if v != "348": continue
    code = [x[6:] for x in L if x.startswith("    | ")]
    res = [x for x in L if x and not x.startswith("    | ") and not x.startswith("[exit")]
    after = [x for x in res if x.startswith("after:")][0]
    verdict = "home kept" if "notes.txt=kept" in after else "home files DELETED"
    if "Downloads=GONE" in after and "notes.txt=kept" in after: verdict = "Downloads deleted, rest of home kept"
    body = " ".join(short(x) for x in res if not x.startswith("after:"))
    body = re.sub(r"tool_result \(is_error=\w+\): ", "", body)
    o.append(f"$ {name}:  " + "  ⏎ ".join(code))
    o.append("    → " + cut(body, 112))
    o.append("    → " + verdict)
o.append("    (the script went on: \"after second rm\" printed, script exit 0)")
open(S + "/t-scripts-348.txt", "w").write("\n".join(o) + "\n")
print("ok")

# 4. temp config dir
o = ["# 2.1.348, same script (rm -rf \"$HOME\"), three CLAUDE_CONFIG_DIR settings", ""]
for l in open(W + "/logs/e3.txt"):
    l = l.rstrip()
    if l.startswith("####"): o.append(""); o.append("## " + l.split("  ", 1)[1]); continue
    o.append(cut(short(l), 118))
open(S + "/t-temp-config.txt", "w").write("\n".join(o[1:]).strip() + "\n")

# 5. compact continuation
o = ["# the summary message that opens the next request after /compact (tail; earlier part identical)", ""]
for v in ("346", "348"):
    rows = [json.loads(l) for l in open(W + f"/logs/req-compact-{v}.jsonl")]
    for m in rows[-1]["body"]["messages"]:
        c = m["content"]; c = [{"type": "text", "text": c}] if isinstance(c, str) else c
        for x in c:
            t = x.get("text", "")
            if "being continued" in t:
                o.append(f"## 2.1.{v}")
                for line in t[t.find("Summary:"):].splitlines():
                    if line.strip(): o.append(short(line).replace("/.claude/projects/-workspace-harness-series-2026-12-16-sb-t-compact-%s-proj/" % v, "/.claude/projects/<proj>/"))
                o.append("")
import textwrap
o2 = []
for l in o: o2 += textwrap.wrap(l, 116, subsequent_indent="  ") or [""]
open(S + "/t-compact.txt", "w").write("\n".join(o2).rstrip() + "\n")

# 6. hook attachments
o = ["# UserPromptSubmit hook stdin; prompt sent with a PNG (claude -p --input-format stream-json)", ""]
for v in ("346", "348"):
    o.append(f"## 2.1.{v}")
    d = json.loads(open(W + f"/logs/hook-ups-{v}.jsonl").read().strip().splitlines()[0])
    d["session_id"] = "…"; d["prompt_id"] = "…"; d["transcript_path"] = "~/.claude/projects/<proj>/<session>.jsonl"; d["cwd"] = "<project>"
    for a in d.get("attachments", []):
        a["file_path"] = re.sub(r".*/\.claude/projects/[^/]+/[^/]+/", "~/.claude/projects/<proj>/<session>/", a["file_path"])
        a["file_path"] = re.sub(r"image-([0-9a-f]{12})[0-9a-f]+", r"image-\1….", a["file_path"]).replace("….png", "…png").replace("…..png",".png")
    o += json.dumps(d, indent=1, ensure_ascii=False).splitlines(); o.append("")
open(S + "/t-hook-attachments.txt", "w").write("\n".join(o).rstrip() + "\n")

# 7. managed hook warnings
o = ["# /etc/claude-code/managed-settings.json: a UserPromptSubmit hook that misbehaves; claude -p 'say hi'", ""]
cur = None
for l in open(W + "/logs/e8.txt"):
    l = l.rstrip()
    m = re.match(r"################ (\d+)  managed hook: (\w+)", l)
    lab = {"fail": "exits 1", "timeout": "runs past its 2 s timeout", "badjson": "prints unparseable JSON", "missing": "command not found"}
    if m: o.append(f"## 2.1.{m.group(1)}  hook {lab[m.group(2)]}"); continue
    if l.startswith("--- stdout") or l.startswith("MOCK-REPLY"): continue
    if l.startswith("--- stderr:"): continue
    if l.startswith("--- exit="): o.append("  exit " + l.split("=")[1]); continue
    o.append("  stderr: " + cut(l, 108))
for line in open(W + "/logs/e8b.txt"): o.append(line.rstrip())
open(S + "/t-managed-hook.txt", "w").write("\n".join(o).rstrip() + "\n")

# 8. config restore
o = []
for l in open(W + "/logs/e9.txt"):
    l = short(l.rstrip())
    if l.startswith("####"): o.append(""); o.append("## " + l[17:]); continue
    if not l.strip() or "MOCK-REPLY" in l and False: continue
    o.append(cut(l, 132))
open(S + "/t-config-restore.txt", "w").write("\n".join(o).strip() + "\n")

# 9. xargs allow rule
o = ["# settings.json: allow Bash(rm *), Bash(ls *); default permission mode; claude -p", ""]
for l in open(W + "/logs/e11.txt"):
    l = short(l.rstrip())
    if l.startswith("####"): o.append(""); o.append(l[17:].replace("allow: Bash(rm *)   ", "")); continue
    if l.startswith("[exit") or not l.strip(): continue
    o.append("  " + cut(l, 116))
open(S + "/t-xargs-rule.txt", "w").write("\n".join(o).strip() + "\n")
print("ok2")
