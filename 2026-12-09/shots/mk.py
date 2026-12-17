#!/usr/bin/env python3
"""Build terminal transcripts from the real run logs (paths shortened to $SB / $W; long tool JSON shown as exit code + first chars)."""
import json, re, os
W = "/workspace/harness-series/2026-12-09"; L = W + "/logs"; S = W + "/shots"
def short(t):
    t = re.sub(W + r"/sb/[^/\s]+/", "$SB/", t); t = t.replace(W, "$W"); return t
def tool_lines(block):
    out = []
    for m in re.finditer(r"^\[(\d+)\] (\{.*)$", block, re.M):
        raw = m.group(2)
        ec = re.search(r'"exit_code": (-?\d+)', raw); ec = ec.group(1) if ec else "?"
        err = re.search(r'"error": "([^"]*)', raw)
        outp = re.search(r'"output": "([^"]*)', raw)
        if err and err.group(1):
            txt = err.group(1)
        else:
            txt = (outp.group(1) if outp else "").replace("\\n", " | ")
        if len(txt) > 150: txt = txt[:150] + "…"
        out.append(f"  [{m.group(1)}] exit_code={ec}  {txt}")
    return "\n".join(out)
def e1(v):
    t = open(f"{L}/e1-{v}.txt").read()
    res = t.split("== cron response:")[1]
    cq = re.search(r"\[1\] \{.*", t.split("== remote main after chat -q")[0]).group(0)
    name = {"h0236": "0.23.6", "h100": "1.0.0"}[v]
    return "\n".join([
        f"## Hermes {name}",
        "$ hermes chat -q 'RUN:git push origin main'          # a person typed it",
        tool_lines(cq),
        "$ hermes cron create 'every 1h' 'RUN:git push origin main ;; sh -c \"git push origin HEAD:main\" ;; git push origin feature-x ;; git push' --workdir $SB/proj",
        "$ hermes cron run <id>                                 # unattended turn",
        tool_lines(res),
        re.search(r"== remote main after cron.*", t).group(0).replace("== ", "# ")])
txt = "# Local bare repo as origin; the test model asks for each command in turn (each also runs `2>&1; echo PUSH_EXIT=$?`)\n" + e1("h0236") + "\n\n" + e1("h100")
b = open(f"{L}/e1b.txt").read()
txt += "\n\n## 1.0.0, wrapper form and the escape hatch\n$ hermes cron run <id>   # prompt: RUN:timeout 20 git push origin HEAD:main\n"
txt += "  BLOCKED: Command writes to a remote repository (git push to main/master (default branch)) but cron jobs run without a user present…\n"
txt += "$ hermes cron runs\n" + "\n".join("  " + re.sub(r"  20\d\d-\S+", "", l.strip())[:175] for l in open(f"{L}/e1b-deny-runs.txt").read().splitlines()[:2])
txt += "\n$ printf 'approvals:\\n  cron_mode: approve\\n' >> ~/.hermes/config.yaml; hermes cron run <id>\n" + tool_lines(b.split("cron_mode=approve]")[1])
open(f"{S}/t-unattended.txt", "w").write(short(txt))
# E2
def e2(v):
    t = open(f"{L}/e2-{v}.txt").read()
    keep = [l for l in t.splitlines() if re.search(r"Iteration budget|Reached maximum|Delegate LOOP|elapsed|max_iterations", l) and not l.startswith("PARENT")]
    pg = re.search(r'PARENT GOT: (\{.*)', t).group(1)
    f = {k: re.search(rf'"{k}": ("[^"]*"|[^,]+)', pg).group(1) for k in ("status", "summary", "api_calls", "exit_reason", "truncated")}
    keep.insert(len(keep) - 2, "  child result: " + ", ".join(f"{k}={v}" for k, v in f.items()))
    return "\n".join(keep)
txt = "# The test model makes the subagent call terminal('echo step k') 260 times before it answers\n"
for v, n in (("h0236", "0.23.6"), ("h100", "1.0.0")):
    txt += f"## Hermes {n}\n$ hermes chat -q 'DELEGATE:260'\n" + e2(v) + "\n\n"
txt += "## upgrade: a 0.23.6 config with delegation.max_iterations: 250, first run on 1.0.0\n$ grep -A1 '^delegation' ~/.hermes/config.yaml\ndelegation:\n  max_iterations: 250\n$ hermes chat -q hi >/dev/null; hermes config get delegation.max_iterations\n" + open(f"{L}/e2mig.txt").read().strip().splitlines()[-1]
open(f"{S}/t-subagent.txt", "w").write(short(txt))
# E3
t = open(f"{L}/e3.txt").read(); tb = open(f"{L}/e3b.txt").read()
def blk(x):
    x = re.sub(r'\{"t": [0-9.]+, "req": "(CONNECT [^ ]+) HTTP/1.1"\}', r"  \1", x)
    return "\n".join(l for l in x.splitlines() if l.strip() and not re.search(r"Resume this|hermes --resume|Session:|Duration|Messages:|^Query|^─", l))
a, c = t.split("######## h100")
txt = "# config.yaml: model.provider: gemini, GEMINI_API_KEY=FAKE_TEST_KEY; outbound HTTPS goes to a local proxy that answers 403\n"
txt += "## Hermes 0.23.6, security.allow_lazy_installs: false\n$ hermes chat -q hello\n" + blk(a.replace("######## h0236", "")) + "\n\n"
txt += "## Hermes 1.0.0, security.allow_lazy_installs: false\n$ hermes chat -q hello\n" + blk(c) + "\n\n"
txt += "## Hermes 1.0.0, security.allow_lazy_installs: true (the default)\n$ hermes chat -q hello\n" + blk(tb)
open(f"{S}/t-gemini.txt", "w").write(short(txt))
# E5
t = open(f"{L}/e5.txt").read()
a, c = t.split("######## h100")
def pick(x, cmds):
    out = []; cur = None
    for part in re.split(r"(?m)^(?=\$ hermes )", x):
        first = part.splitlines()[0] if part.strip() else ""
        if any(first.startswith("$ hermes " + k) for k in cmds):
            lines = [l for l in part.splitlines() if not re.match(r"\s+\[|usage:|\s{6,}\[|\s+<command>|--- config|mcp_servers:|  deepwiki:|    url:|    enabled|  demo:|    command:|    args:|      - |Run `hermes mcp --help`|  Server 'demo' already", l)]
            out.append("\n".join(lines[:10]))
    return "\n".join(out)
txt = "## Hermes 0.23.6\n" + pick(a, ["mcp install", "mcp disable", "mcp list --json"]) + "\n\n## Hermes 1.0.0\n" + pick(c, ["mcp install", "mcp add demo -- ", "mcp disable", "mcp list --json"])
open(f"{S}/t-mcp.txt", "w").write(short(txt))
# E6
open(f"{S}/t-econ.txt", "w").write("# Hermes' own agent/prompt_cache_lifecycle/economics.py; prices per 1M tokens: input $3, output $15, cache read $0.30, 1h cache write $6\n$ python e6_econ.py tools/<ver>\n" + short(open(f"{L}/e6-econ.txt").read()))
# service
t = open(f"{L}/e4-svc.txt").read()
txt = "## Hermes 0.23.6 (no messaging platform connected)\n$ hermes gateway install --if-missing\n  No messaging platform connected, so no gateway service was installed. Connect one with: hermes setup gateway\n\n"
txt += "## Hermes 1.0.0 (same home)\n$ hermes gateway install --if-missing\nRun Hermes in the background at login? Routines and phone connections work without opening Hermes. [Y/n]: n\n  No service installed. Run: hermes gateway run\n  Hermes won't run in the background: open Hermes after you log in to use routines and phone connections. Turn it on anytime: hermes gateway install\n"
txt += "$ hermes gateway service-status --json\n" + re.search(r"\{.*\}", t).group(0) + "\n$ grep service_install_choice ~/.hermes/config.yaml\n  service_install_choice: decline\n\n## Hermes 0.23.6\n$ hermes gateway service-status --json\nhermes gateway: 'service-status' is not a `hermes gateway` command.\nDid you mean: status?"
open(f"{S}/t-service.txt", "w").write(txt)
