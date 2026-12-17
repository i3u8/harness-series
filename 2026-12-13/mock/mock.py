#!/usr/bin/env python3
"""Local Responses API mock (127.0.0.1 only). /t/<tag>/... picks log dir logs/req/<tag>/.
User text markers: RUN:<cmd> -> shell tool call; ESC -> ask for require_escalated; THINK -> emit reasoning summary."""
import json, os, sys, time, threading, uuid, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(ROOT, "logs", "req")
lock = threading.Lock()

def log(tag, kind, path, headers, raw):
    d = os.path.join(LOGS, tag); os.makedirs(d, exist_ok=True)
    with lock:
        n = len([f for f in os.listdir(d) if f.endswith(".meta.json")]) + 1
        name = f"{n:03d}-{kind}"
        open(os.path.join(d, name + ".json"), "wb").write(raw)
        hdr = {k: ("<redacted>" if k.lower() in ("authorization", "x-api-key", "chatgpt-account-id") else v) for k, v in headers.items()}
        json.dump({"path": path, "time": time.time(), "headers": hdr}, open(os.path.join(d, name + ".meta.json"), "w"), indent=1)

def text_of(item):
    c = item.get("content")
    if isinstance(c, str): return c
    if isinstance(c, list): return " ".join(p.get("text", "") for p in c if isinstance(p, dict))
    return ""

def tool_names(body):
    out = {}
    for t in body.get("tools") or []:
        if t.get("type") in ("function", "custom"): out[t.get("name")] = t
        if t.get("type") == "namespace":
            for s in t.get("tools", []): out[s.get("name")] = s
    return out

def decide(body):
    items = body.get("input") or []
    users = [i for i, it in enumerate(items) if isinstance(it, dict) and it.get("role") == "user" and not text_of(it).startswith("<")]
    lu = users[-1] if users else -1
    utext = text_of(items[lu]) if lu >= 0 else ""
    after = items[lu + 1:]
    outs = [it for it in after if isinstance(it, dict) and it.get("type") in ("function_call_output", "custom_tool_call_output")]
    if outs:
        o = outs[-1].get("output")
        if isinstance(o, list): o = " ".join(p.get("text", "") for p in o if isinstance(p, dict))
        return ("text", "Tool output was:\n" + str(o)[:1500])
    m = re.search(r"RUN:(.+?)(?:\s+ESC)?$", utext.strip(), re.S)
    if m:
        cmd = m.group(1).strip(); esc = utext.strip().endswith("ESC")
        tools = tool_names(body)
        if "exec_command" in tools:
            args = {"cmd": cmd}
            if esc: args.update({"sandbox_permissions": "require_escalated", "justification": "mock asks to write outside the workspace"})
            return ("call", "exec_command", args)
        if "shell_command" in tools:
            args = {"command": cmd}
            if esc: args.update({"sandbox_permissions": "require_escalated", "justification": "mock asks to write outside the workspace"})
            return ("call", "shell_command", args)
        if "shell" in tools:
            args = {"command": ["bash", "-lc", cmd]}
            if esc: args.update({"sandbox_permissions": "require_escalated", "justification": "mock"})
            return ("call", "shell", args)
        return ("text", "no shell tool offered: " + ",".join(tools))
    return ("text", "OK from mock.")

def reply(h, body):
    rid = "resp_" + uuid.uuid4().hex[:16]
    d = decide(body)
    if d[0] == "call":
        item = {"type": "function_call", "id": "fc_" + uuid.uuid4().hex[:12], "call_id": "call_" + uuid.uuid4().hex[:12],
                "name": d[1], "arguments": json.dumps(d[2]), "status": "completed"}
    else:
        item = {"type": "message", "id": "msg_" + uuid.uuid4().hex[:12], "role": "assistant", "status": "completed",
                "content": [{"type": "output_text", "text": d[1], "annotations": []}]}
    think = "THINK" in json.dumps(body.get("input"))[-4000:] and (body.get("reasoning") or {}).get("summary") not in (None, "none")
    usage = {"input_tokens": 1200, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": 12,
             "output_tokens_details": {"reasoning_tokens": 8 if think else 0}, "total_tokens": 1212}
    output = []
    ev = []
    base = {"id": rid, "object": "response", "created_at": int(time.time()), "status": "in_progress", "model": body.get("model"), "output": []}
    ev += [{"type": "response.created", "response": base}, {"type": "response.in_progress", "response": base}]
    idx = 0
    if think:
        rs = {"type": "reasoning", "id": "rs_" + uuid.uuid4().hex[:12], "summary": [], "encrypted_content": "MOCK-CIPHERTEXT"}
        s1 = "**Planning the check**\n\nThe user wants a quick look, so I will read the file once and report."
        ev += [{"type": "response.output_item.added", "output_index": idx, "item": rs},
               {"type": "response.reasoning_summary_part.added", "output_index": idx, "item_id": rs["id"], "summary_index": 0, "part": {"type": "summary_text", "text": ""}},
               {"type": "response.reasoning_summary_text.delta", "output_index": idx, "item_id": rs["id"], "summary_index": 0, "delta": s1},
               {"type": "response.reasoning_summary_text.done", "output_index": idx, "item_id": rs["id"], "summary_index": 0, "text": s1},
               {"type": "response.reasoning_summary_part.done", "output_index": idx, "item_id": rs["id"], "summary_index": 0, "part": {"type": "summary_text", "text": s1}}]
        done = dict(rs, summary=[{"type": "summary_text", "text": s1}])
        ev.append({"type": "response.output_item.done", "output_index": idx, "item": done})
        output.append(done); idx += 1
    if item["type"] == "function_call":
        ev += [{"type": "response.output_item.added", "output_index": idx, "item": dict(item, arguments="", status="in_progress")},
               {"type": "response.function_call_arguments.delta", "output_index": idx, "item_id": item["id"], "delta": item["arguments"]},
               {"type": "response.function_call_arguments.done", "output_index": idx, "item_id": item["id"], "arguments": item["arguments"]},
               {"type": "response.output_item.done", "output_index": idx, "item": item}]
    else:
        txt = item["content"][0]["text"]
        ev += [{"type": "response.output_item.added", "output_index": idx, "item": dict(item, content=[], status="in_progress")},
               {"type": "response.content_part.added", "output_index": idx, "item_id": item["id"], "content_index": 0, "part": {"type": "output_text", "text": "", "annotations": []}},
               {"type": "response.output_text.delta", "output_index": idx, "item_id": item["id"], "content_index": 0, "delta": txt},
               {"type": "response.output_text.done", "output_index": idx, "item_id": item["id"], "content_index": 0, "text": txt},
               {"type": "response.content_part.done", "output_index": idx, "item_id": item["id"], "content_index": 0, "part": item["content"][0]},
               {"type": "response.output_item.done", "output_index": idx, "item": item}]
    output.append(item)
    ev.append({"type": "response.completed", "response": dict(base, status="completed", output=output, usage=usage)})
    h.send_response(200); h.send_header("Content-Type", "text/event-stream"); h.send_header("Cache-Control", "no-cache"); h.end_headers()
    for i, e in enumerate(ev):
        e["sequence_number"] = i
        h.wfile.write(f"event: {e['type']}\n".encode() + b"data: " + json.dumps(e).encode() + b"\n\n"); h.wfile.flush()
        if think: time.sleep(0.05)

def send_json(h, obj, code=200):
    b = json.dumps(obj).encode()
    h.send_response(code); h.send_header("Content-Type", "application/json"); h.send_header("Content-Length", str(len(b))); h.end_headers(); h.wfile.write(b)

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    def log_message(self, *a): sys.stderr.write("%s %s\n" % (self.command, self.path))
    def tp(self):
        m = re.match(r"^/t/([^/]+)(/.*)$", self.path)
        return (m.group(1), m.group(2)) if m else ("default", self.path)
    def do_GET(self):
        tag, p = self.tp(); log(tag, "GET", p, dict(self.headers), b"")
        if "upgrade" in (self.headers.get("Connection") or "").lower():
            return send_json(self, {"error": "no websocket"}, 426)
        if p.split("?")[0].rstrip("/").endswith("/models"):
            return send_json(self, {"object": "list", "data": [{"id": "gpt-mock", "object": "model"}]})
        send_json(self, {})
    def do_POST(self):
        tag, p = self.tp()
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        q = p.split("?")[0]
        log(tag, q.strip("/").replace("/", "_")[-30:], p, dict(self.headers), raw)
        try: body = json.loads(raw or b"{}")
        except Exception: body = {}
        if q.endswith("/responses"): return reply(self, body)
        send_json(self, {})

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 18090), H).serve_forever()
