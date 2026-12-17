#!/usr/bin/env python3
"""Scripted OpenAI Chat Completions mock (127.0.0.1:18190). /t/<tag>/v1/... logs each request body
under logs/req/<tag>/. Script lives in the latest user message:
  RUN:<cmd1> ;; <cmd2>   -> terminal tool calls one by one, then a text reply quoting outputs
  DELEGATE:<N>           -> parent calls delegate_task(goal="LOOP:<N>")
  LOOP:<N>               -> (child) calls terminal 'echo step k' until k==N, then text
anything else            -> plain text "ok"."""
import json, os, re, time, threading, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(ROOT, "logs", "req")
lock = threading.Lock(); cnt = {}
def log(tag, raw, headers, path):
    d = os.path.join(LOGS, tag); os.makedirs(d, exist_ok=True)
    with lock:
        cnt[tag] = cnt.get(tag, len([f for f in os.listdir(d) if f.endswith('.json') and not f.endswith('.meta.json')])) + 1
        n = cnt[tag]
    open(os.path.join(d, f"{n:04d}.json"), "wb").write(raw)
    h = {k: v for k, v in headers.items() if k.lower() not in ("authorization", "api-key", "x-api-key")}
    json.dump({"path": path, "t": time.time(), "headers": h}, open(os.path.join(d, f"{n:04d}.meta.json"), "w"), indent=1)
def text_of(c):
    if isinstance(c, str): return c
    if isinstance(c, list): return " ".join(p.get("text", "") for p in c if isinstance(p, dict))
    return ""
def decide(body):
    msgs = body.get("messages", [])
    tools = [t.get("function", {}).get("name") for t in body.get("tools", []) or []]
    # last user msg index containing a directive
    idx = None
    for i in range(len(msgs) - 1, -1, -1):
        if msgs[i].get("role") == "user" and re.search(r"RUN:|DELEGATE:|LOOP:", text_of(msgs[i].get("content"))):
            idx = i; break
    if idx is None:
        return ("text", "ok")
    u = text_of(msgs[idx]["content"])
    results = [text_of(m.get("content")) for m in msgs[idx + 1:] if m.get("role") == "tool"]
    k = len(results)
    m = re.search(r"LOOP:(\d+)", u)
    if m and "delegate_task" not in u:
        n = int(m.group(1))
        if k < n: return ("tool", "terminal", {"command": f"echo step {k+1}"})
        return ("text", f"LOOP DONE after {k} tool calls")
    m = re.search(r"DELEGATE:(\d+)", u)
    if m:
        if k == 0: return ("tool", "delegate_task", {"goal": f"LOOP:{m.group(1)} (call the terminal tool repeatedly as instructed by the test model)"})
        return ("text", "PARENT GOT: " + results[0][:600])
    m = re.search(r"RUN:(.*)", u, re.S)
    cmds = [c.strip() for c in m.group(1).strip().split(";;") if c.strip()]
    if k < len(cmds): return ("tool", "terminal", {"command": cmds[k]})
    return ("text", "\n".join(f"[{i+1}] {r[:400]}" for i, r in enumerate(results)))
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._send(200, {"object": "list", "data": [{"id": "mock-model", "object": "model", "owned_by": "mock", "context_length": 200000}]})
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
        m = re.match(r"/t/([^/]+)/", self.path); tag = m.group(1) if m else "default"
        log(tag, raw, dict(self.headers), self.path)
        try: body = json.loads(raw)
        except Exception: body = {}
        d = decide(body); cid = "chatcmpl-" + uuid.uuid4().hex[:12]; model = body.get("model", "mock-model")
        usage = {"prompt_tokens": 1000, "completion_tokens": 20, "total_tokens": 1020}
        if d[0] == "tool":
            tc = {"id": "call_" + uuid.uuid4().hex[:10], "type": "function", "function": {"name": d[1], "arguments": json.dumps(d[2])}}
            msg = {"role": "assistant", "content": None, "tool_calls": [tc]}; fr = "tool_calls"
        else:
            msg = {"role": "assistant", "content": d[1]}; fr = "stop"
        if not body.get("stream"):
            return self._send(200, {"id": cid, "object": "chat.completion", "created": int(time.time()), "model": model, "choices": [{"index": 0, "message": msg, "finish_reason": fr}], "usage": usage})
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-cache"); self.send_header("Connection", "close"); self.end_headers()
        def ev(o): self.wfile.write(b"data: " + json.dumps(o).encode() + b"\n\n"); self.wfile.flush()
        base = {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()), "model": model}
        if d[0] == "tool":
            t = msg["tool_calls"][0]
            ev({**base, "choices": [{"index": 0, "delta": {"role": "assistant", "tool_calls": [{"index": 0, "id": t["id"], "type": "function", "function": {"name": t["function"]["name"], "arguments": ""}}]}, "finish_reason": None}]})
            ev({**base, "choices": [{"index": 0, "delta": {"tool_calls": [{"index": 0, "function": {"arguments": t["function"]["arguments"]}}]}, "finish_reason": None}]})
        else:
            ev({**base, "choices": [{"index": 0, "delta": {"role": "assistant", "content": msg["content"]}, "finish_reason": None}]})
        ev({**base, "choices": [{"index": 0, "delta": {}, "finish_reason": fr}]})
        ev({**base, "choices": [], "usage": usage})
        self.wfile.write(b"data: [DONE]\n\n"); self.wfile.flush(); self.close_connection = True
ThreadingHTTPServer(("127.0.0.1", 18190), H).serve_forever()
