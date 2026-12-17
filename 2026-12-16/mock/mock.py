#!/usr/bin/env python3
"""Minimal Anthropic Messages API mock: logs every request body, streams fixed replies."""
import json, sys, time, os, itertools
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LOG = os.environ.get("MOCK_LOG", "requests.jsonl")
PORT = int(os.environ.get("MOCK_PORT", "8853"))
cnt = itertools.count(1)

def last_user_text(body):
    msgs = body.get("messages", [])
    if not msgs: return "", None
    us = [x for x in msgs if x.get("role") == "user"]
    if not us: return "", None
    m = us[-1]
    c = m.get("content")
    if isinstance(c, str): return c, None
    txt, tr = [], None
    for b in c:
        if b.get("type") == "text": txt.append(b.get("text", ""))
        if b.get("type") == "tool_result": tr = b
    return "\n".join(txt), tr

def decide(body):
    txt, tr = last_user_text(body)
    if tr is not None:
        c = tr.get("content"); 
        if isinstance(c, list): c = " ".join(x.get("text","") for x in c if isinstance(x, dict))
        return {"text": "MOCK: got tool_result (is_error=%s): %s" % (tr.get("is_error"), str(c)[:300])}
    if "summar" in txt.lower() and len(txt) > 400 and "CALLBASH" not in txt[-200:]:
        return {"text": "<analysis>mock</analysis>\n<summary>MOCK SUMMARY: the user is renaming config keys in proj/README.md; next step was to update the docs.</summary>"}
    for line in txt.splitlines()[::-1]:
        if "CALLSKILL:" in line:
            name = line.split("CALLSKILL:")[1].strip().split()[0]
            return {"tool": ("Skill", {"skill": name})}
        if "CALLBASH:" in line:
            return {"tool": ("Bash", {"command": line.split("CALLBASH:")[1].strip(), "description": "mock bash"})}
    return {"text": "MOCK-REPLY: ok (%d chars in last user turn)" % len(txt)}

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_HEAD(self):
        self.send_response(200); self.send_header("content-length", "0"); self.end_headers()
    def do_GET(self):
        n = next(cnt)
        with open(LOG, "a") as f: f.write(json.dumps({"n": n, "t": time.time(), "method": "GET", "path": self.path}) + "\n")
        self._send(200, {"data": [], "has_more": False})
    def do_POST(self):
        n = next(cnt)
        raw = self.rfile.read(int(self.headers.get("content-length", 0) or 0))
        try: body = json.loads(raw or b"{}")
        except Exception: body = {"_raw": raw.decode("utf8", "replace")}
        hdr = {k: v for k, v in self.headers.items() if k.lower() not in ("x-api-key", "authorization")}
        with open(LOG, "a") as f: f.write(json.dumps({"n": n, "t": time.time(), "path": self.path, "headers": hdr, "body": body}) + "\n")
        if "count_tokens" in self.path: return self._send(200, {"input_tokens": 1000})
        if not self.path.startswith("/v1/messages"): return self._send(200, {})
        d = decide(body); model = body.get("model", "mock")
        mid = "msg_mock_%d" % n
        if d.get("tool"):
            name, inp = d["tool"]
            content = [{"type": "tool_use", "id": "toolu_mock_%d" % n, "name": name, "input": inp}]; stop = "tool_use"
        else:
            content = [{"type": "text", "text": d["text"]}]; stop = "end_turn"
        usage = {"input_tokens": (190000 if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "BIG")) and "summar" not in json.dumps(body.get("messages", [])[-1:]).lower() else 10), "output_tokens": 5, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
        if not body.get("stream"):
            return self._send(200, {"id": mid, "type": "message", "role": "assistant", "model": model, "content": content, "stop_reason": stop, "stop_sequence": None, "usage": usage})
        self.send_response(200); self.send_header("content-type", "text/event-stream"); self.send_header("cache-control", "no-cache"); self.send_header("connection", "close"); self.end_headers()
        def ev(t, o):
            self.wfile.write(("event: %s\ndata: %s\n\n" % (t, json.dumps(o))).encode()); self.wfile.flush()
        ev("message_start", {"type": "message_start", "message": {"id": mid, "type": "message", "role": "assistant", "model": model, "content": [], "stop_reason": None, "stop_sequence": None, "usage": usage}})
        for i, c in enumerate(content):
            if c["type"] == "text":
                ev("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                ev("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": c["text"]}})
            else:
                ev("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": c["id"], "name": c["name"], "input": {}}})
                ev("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(c["input"])}})
            ev("content_block_stop", {"type": "content_block_stop", "index": i})
        ev("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}})
        ev("message_stop", {"type": "message_stop"})
        self.close_connection = True

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
