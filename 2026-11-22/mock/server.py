#!/usr/bin/env python3
"""Minimal mock of OpenAI Responses / Chat Completions, Anthropic Messages and Gemini
generateContent. Logs every request body verbatim. URL prefix /t/<tag>/... picks the log dir."""
import json, os, sys, time, threading, uuid, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(ROOT, "logs")
WORKFILE = os.environ.get("MOCK_FILE", "/workspace/harness-series/2026-11-22/proj/hello.txt")
FAKE_INPUT = int(os.environ.get("MOCK_INPUT_TOKENS", "1200"))
lock = threading.Lock()
counters = {}

def log(tag, kind, path, headers, raw):
    d = os.path.join(LOGS, tag); os.makedirs(d, exist_ok=True)
    with lock:
        if tag not in counters:
            counters[tag] = len([f for f in os.listdir(d) if f.endswith(".meta.json")])
        n = counters[tag] + 1; counters[tag] = n
    name = f"{n:03d}-{kind}"
    with open(os.path.join(d, name + ".json"), "wb") as f: f.write(raw)
    hdr = {k: v for k, v in headers.items() if k.lower() not in ("authorization", "x-api-key", "x-goog-api-key", "api-key")}
    with open(os.path.join(d, name + ".meta.json"), "w") as f:
        json.dump({"path": path, "time": time.time(), "headers": hdr}, f, indent=1)
    return n

def pick_tool(tools, names):
    """tools: list of (name, schema). Return (name, args) for the first preferred tool."""
    by = {n: s for n, s in tools}
    for want in ["read", "Read", "read_file", "exec_command", "shell", "bash", "Bash", "run_shell_command", "shell_command"]:
        if want in by:
            return want, fill_args(want, by[want] or {})
    return None, None

def fill_args(name, schema):
    props = (schema or {}).get("properties", {}) or {}
    req = (schema or {}).get("required", list(props.keys())[:1]) or []
    args = {}
    for k in req:
        p = props.get(k, {}); t = p.get("type")
        lk = k.lower()
        if "path" in lk or "file" in lk or lk == "absolute_path":
            args[k] = WORKFILE
        elif "command" in lk or lk == "cmd":
            args[k] = ["bash", "-lc", f"cat {WORKFILE}"] if t == "array" else f"cat {WORKFILE}"
        elif t == "array": args[k] = []
        elif t == "boolean": args[k] = False
        elif t in ("integer", "number"): args[k] = 1
        else: args[k] = "x"
    if name in ("exec_command",) and "cmd" not in args: args["cmd"] = f"cat {WORKFILE}"
    return args

def sse(h, events, anthropic=False):
    h.send_response(200)
    h.send_header("Content-Type", "text/event-stream"); h.send_header("Cache-Control", "no-cache")
    h.end_headers()
    for ev in events:
        typ = ev.get("type", "")
        if anthropic or typ:
            h.wfile.write(f"event: {typ}\n".encode())
        h.wfile.write(b"data: " + json.dumps(ev).encode() + b"\n\n"); h.wfile.flush()
    if not anthropic and not events[-1].get("type"):
        h.wfile.write(b"data: [DONE]\n\n")

def send_json(h, obj, code=200):
    b = json.dumps(obj).encode()
    h.send_response(code); h.send_header("Content-Type", "application/json")
    h.send_header("Content-Length", str(len(b))); h.end_headers(); h.wfile.write(b)

SUMMARY = """## Objective
- Read hello.txt and report its contents.

## Requirements
- (none)

## Decisions
- (none)

## Work State
### Completed
- Read hello.txt once.

### Active
- (none)

### Blocked
- (none)

## Next Move
1. (none)

## Relevant Files
- `hello.txt`: the file the user asked about

## Important Context
- (none)"""

# ---------- OpenAI Responses ----------
def responses_tools(body):
    out = []
    for t in body.get("tools") or []:
        if t.get("type") == "function": out.append((t.get("name"), t.get("parameters")))
        elif t.get("type") == "custom": out.append((t.get("name"), None))
    for it in body.get("input") or []:  # additional_tools items
        if isinstance(it, dict) and it.get("type") == "additional_tools":
            for t in it.get("tools", []):
                if t.get("type") == "function": out.append((t.get("name"), t.get("parameters")))
    return out

def has_codex_exec(body):
    for it in body.get("input") or []:
        if isinstance(it, dict) and it.get("type") == "additional_tools":
            for ns in it.get("tools", []):
                for t in ns.get("tools", []) if ns.get("type") == "namespace" else [ns]:
                    if t.get("type") == "custom" and t.get("name") == "exec": return True
    return False

def responses_decide(body):
    inp = body.get("input")
    items = inp if isinstance(inp, list) else [{"role": "user", "content": inp}]
    last = items[-1] if items else {}
    if isinstance(last, dict) and last.get("type") == "compaction_trigger":
        return ("compaction",)
    if isinstance(last, dict) and last.get("role") == "user" and re.search(r"You MUST summarize|summary template", json.dumps(last.get("content"))):
        return ("text", SUMMARY)
    lu = max([k for k, i in enumerate(items) if isinstance(i, dict) and i.get("role") == "user"] or [-1])
    called = any(isinstance(i, dict) and i.get("type") in ("function_call", "custom_tool_call", "local_shell_call") for i in items[lu + 1:])
    if isinstance(last, dict) and last.get("type") in ("function_call_output", "custom_tool_call_output"):
        return ("text", "The file says hello from the mock. Done.")
    if not called and lu >= 0 and not any(isinstance(i, dict) and i.get("type") == "compaction" for i in items[lu + 1:]):
        if has_codex_exec(body):
            return ("custom", "exec", 'const r = await tools.exec_command({cmd: "cat %s"});\ntext(r);' % WORKFILE)
        name, args = pick_tool(responses_tools(body), None)
        if name: return ("call", name, args)
    return ("text", "OK from mock.")

CUR = threading.local()
def fake_input():
    t = getattr(CUR, "tag", "")
    m = re.search(r"-big(\d+)", t)
    return int(m.group(1)) if m else FAKE_INPUT
def responses_usage(body=None):
    n = fake_input()
    if body is not None and "-dyn" in getattr(CUR, "tag", ""):
        hist = [i for i in (body.get("input") or []) if not (isinstance(i, dict) and i.get("role") in ("developer", "system"))]
        n = 2000 + 4000 * len(hist)
    return {"input_tokens": n, "input_tokens_details": {"cached_tokens": 0},
            "output_tokens": 12, "output_tokens_details": {"reasoning_tokens": 0}, "total_tokens": n + 12}

def responses_reply(h, body):
    rid = "resp_" + uuid.uuid4().hex[:16]
    d = responses_decide(body)
    if d[0] == "compaction":
        item = {"type": "compaction", "id": "cmp_" + uuid.uuid4().hex[:12], "encrypted_content": "MOCK-ENCRYPTED-CHECKPOINT"}
    elif d[0] == "custom":
        item = {"type": "custom_tool_call", "id": "ctc_" + uuid.uuid4().hex[:12], "call_id": "call_" + uuid.uuid4().hex[:12],
                "name": d[1], "input": d[2], "status": "completed"}
    elif d[0] == "call":
        cid = "call_" + uuid.uuid4().hex[:12]
        item = {"type": "function_call", "id": "fc_" + uuid.uuid4().hex[:12], "call_id": cid, "name": d[1],
                "arguments": json.dumps(d[2]), "status": "completed"}
    else:
        item = {"type": "message", "id": "msg_" + uuid.uuid4().hex[:12], "role": "assistant", "status": "completed",
                "content": [{"type": "output_text", "text": d[1], "annotations": []}]}
    resp = {"id": rid, "object": "response", "created_at": int(time.time()), "status": "completed",
            "model": body.get("model"), "output": [item], "usage": responses_usage(body)}
    if not body.get("stream"):
        return send_json(h, resp)
    base = dict(resp, status="in_progress", output=[], usage=None)
    ev = [{"type": "response.created", "sequence_number": 0, "response": base},
          {"type": "response.in_progress", "sequence_number": 1, "response": base}]
    if item["type"] == "custom_tool_call":
        ev += [{"type": "response.output_item.added", "output_index": 0, "item": dict(item, input="", status="in_progress")},
               {"type": "response.custom_tool_call_input.delta", "output_index": 0, "item_id": item["id"], "delta": item["input"]},
               {"type": "response.custom_tool_call_input.done", "output_index": 0, "item_id": item["id"], "input": item["input"]},
               {"type": "response.output_item.done", "output_index": 0, "item": item}]
    elif item["type"] == "compaction":
        ev += [{"type": "response.output_item.added", "output_index": 0, "item": item},
               {"type": "response.output_item.done", "output_index": 0, "item": item}]
    elif item["type"] == "function_call":
        ev += [{"type": "response.output_item.added", "output_index": 0, "item": dict(item, arguments="", status="in_progress")},
               {"type": "response.function_call_arguments.delta", "output_index": 0, "item_id": item["id"], "delta": item["arguments"]},
               {"type": "response.function_call_arguments.done", "output_index": 0, "item_id": item["id"], "arguments": item["arguments"]},
               {"type": "response.output_item.done", "output_index": 0, "item": item}]
    else:
        txt = item["content"][0]["text"]
        ev += [{"type": "response.output_item.added", "output_index": 0, "item": dict(item, content=[], status="in_progress")},
               {"type": "response.content_part.added", "output_index": 0, "item_id": item["id"], "content_index": 0, "part": {"type": "output_text", "text": "", "annotations": []}},
               {"type": "response.output_text.delta", "output_index": 0, "item_id": item["id"], "content_index": 0, "delta": txt},
               {"type": "response.output_text.done", "output_index": 0, "item_id": item["id"], "content_index": 0, "text": txt},
               {"type": "response.content_part.done", "output_index": 0, "item_id": item["id"], "content_index": 0, "part": item["content"][0]},
               {"type": "response.output_item.done", "output_index": 0, "item": item}]
    ev.append({"type": "response.completed", "response": resp})
    for i, e in enumerate(ev): e["sequence_number"] = i
    sse(h, ev)

def compact_reply(h, body):
    out = [{"type": "message", "role": "user", "content": [{"type": "input_text", "text": "(kept user turn)"}]},
           {"type": "compaction", "id": "cmp_" + uuid.uuid4().hex[:10], "encrypted_content": "MOCKCOMPACTED"}]
    send_json(h, {"id": "resp_c" + uuid.uuid4().hex[:10], "object": "response.compaction", "created_at": int(time.time()),
                  "output": out, "usage": responses_usage()})

# ---------- Chat Completions ----------
def chat_reply(h, body):
    msgs = body.get("messages", [])
    last = msgs[-1] if msgs else {}
    tools = [(t["function"]["name"], t["function"].get("parameters")) for t in body.get("tools") or [] if t.get("type") == "function"]
    nusers = sum(1 for m in msgs if m.get("role") == "user")
    calls = sum(len(m.get("tool_calls") or []) for m in msgs if m.get("role") == "assistant")
    name = args = None
    if last.get("role") != "tool" and calls < nusers and tools:
        name, args = pick_tool(tools, None)
    cid = "chatcmpl-" + uuid.uuid4().hex[:10]
    usage = {"prompt_tokens": FAKE_INPUT, "completion_tokens": 10, "total_tokens": FAKE_INPUT + 10,
             "prompt_tokens_details": {"cached_tokens": 0}}
    if name:
        tc = {"id": "call_" + uuid.uuid4().hex[:10], "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}
        msg = {"role": "assistant", "content": None, "tool_calls": [tc]}; fr = "tool_calls"
    else:
        msg = {"role": "assistant", "content": "The file says hello from the mock. Done." if last.get("role") == "tool" else "OK from mock."}; fr = "stop"
    if not body.get("stream"):
        return send_json(h, {"id": cid, "object": "chat.completion", "created": int(time.time()), "model": body.get("model"),
                             "choices": [{"index": 0, "message": msg, "finish_reason": fr}], "usage": usage})
    ch = lambda delta, fr=None, u=None: {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()), "model": body.get("model"),
                                         "choices": [{"index": 0, "delta": delta, "finish_reason": fr}], **({"usage": u} if u else {})}
    if name:
        tc0 = dict(index=0, **tc)
        ev = [ch({"role": "assistant", "content": None, "tool_calls": [tc0]}), ch({}, fr, usage)]
    else:
        ev = [ch({"role": "assistant", "content": msg["content"]}), ch({}, fr, usage)]
    h.send_response(200); h.send_header("Content-Type", "text/event-stream"); h.end_headers()
    for e in ev: h.wfile.write(b"data: " + json.dumps(e).encode() + b"\n\n")
    h.wfile.write(b"data: [DONE]\n\n"); h.wfile.flush()

# ---------- Anthropic Messages ----------
def anthropic_reply(h, body):
    msgs = body.get("messages", [])
    last = msgs[-1] if msgs else {}
    lc = last.get("content")
    is_tool_result = isinstance(lc, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in lc)
    tools = [(t.get("name"), t.get("input_schema")) for t in body.get("tools") or [] if "name" in t]
    nusers = sum(1 for m in msgs if m.get("role") == "user" and not (isinstance(m.get("content"), list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in m["content"])))
    calls = sum(1 for m in msgs if m.get("role") == "assistant" and isinstance(m.get("content"), list) for b in m["content"] if isinstance(b, dict) and b.get("type") == "tool_use")
    name = args = None
    lastu = json.dumps(lc) if lc is not None else ""
    is_summary = bool(re.search(r"CRITICAL: Respond with TEXT ONLY|create a detailed summary", lastu))
    if is_summary:
        block = {"type": "text", "text": "<summary>User asked to read hello.txt; it says hello from the mock.</summary>"}
    if not is_tool_result and not is_summary and calls < nusers and tools and len(tools) > 3:
        name, args = pick_tool(tools, None)
    mid = "msg_" + uuid.uuid4().hex[:16]
    usage = {"input_tokens": fake_input(), "output_tokens": 10, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
    if name:
        block = {"type": "tool_use", "id": "toolu_" + uuid.uuid4().hex[:16], "name": name, "input": args}; stop = "tool_use"
    elif is_summary:
        stop = "end_turn"
    else:
        block = {"type": "text", "text": "The file says hello from the mock. Done." if is_tool_result else "OK from mock."}; stop = "end_turn"
    msg = {"id": mid, "type": "message", "role": "assistant", "model": body.get("model"), "content": [block],
           "stop_reason": stop, "stop_sequence": None, "usage": usage}
    if not body.get("stream"):
        return send_json(h, msg)
    ev = [{"type": "message_start", "message": dict(msg, content=[], stop_reason=None)}]
    if name:
        ev += [{"type": "content_block_start", "index": 0, "content_block": dict(block, input={})},
               {"type": "content_block_delta", "index": 0, "delta": {"type": "input_json_delta", "partial_json": json.dumps(args)}}]
    else:
        ev += [{"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
               {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": block["text"]}}]
    ev += [{"type": "content_block_stop", "index": 0},
           {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 10}},
           {"type": "message_stop"}]
    sse(h, ev, anthropic=True)

# ---------- Gemini ----------
def gemini_reply(h, body, stream):
    contents = body.get("contents", [])
    last = contents[-1] if contents else {}
    parts = last.get("parts", [])
    is_resp = any("functionResponse" in p for p in parts)
    decls = []
    for t in body.get("tools") or []:
        for f in t.get("functionDeclarations") or t.get("function_declarations") or []:
            decls.append((f["name"], f.get("parameters") or f.get("parametersJsonSchema")))
    nusers = sum(1 for c in contents if c.get("role") == "user" and not any("functionResponse" in p for p in c.get("parts", [])))
    calls = sum(1 for c in contents if c.get("role") == "model" for p in c.get("parts", []) if "functionCall" in p)
    name = args = None
    if not is_resp and calls < nusers and decls:
        name, args = pick_tool(decls, None)
    part = {"functionCall": {"name": name, "args": args}} if name else {"text": "The file says hello from the mock. Done." if is_resp else "OK from mock."}
    obj = {"candidates": [{"content": {"role": "model", "parts": [part]}, "finishReason": "STOP", "index": 0}],
           "usageMetadata": {"promptTokenCount": FAKE_INPUT, "candidatesTokenCount": 10, "totalTokenCount": FAKE_INPUT + 10},
           "modelVersion": "mock"}
    if not stream: return send_json(h, obj)
    h.send_response(200); h.send_header("Content-Type", "text/event-stream"); h.end_headers()
    h.wfile.write(b"data: " + json.dumps(obj).encode() + b"\r\n\r\n"); h.wfile.flush()

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    def log_message(self, *a): sys.stderr.write("%s %s\n" % (self.command, self.path))
    def tag_path(self):
        m = re.match(r"^/t/([^/]+)(/.*)$", self.path)
        return (m.group(1), m.group(2)) if m else ("default", self.path)
    def do_GET(self):
        tag, p = self.tag_path()
        log(tag, "GET", p, dict(self.headers), b"")
        if p.rstrip("/").endswith("/models"):
            return send_json(self, {"object": "list", "data": [{"id": "gpt-6.2-sol", "object": "model"}], "models": []})
        send_json(self, {})
    def do_HEAD(self):
        self.send_response(200); self.end_headers()
    def do_POST(self):
        tag, p = self.tag_path()
        CUR.tag = tag
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        q = p.split("?")[0]
        kind = q.strip("/").replace("/", "_").replace(":", "_")[-40:]
        log(tag, kind, p, dict(self.headers), raw)
        try: body = json.loads(raw or b"{}")
        except Exception: body = {}
        if q.endswith("/responses/compact"): return compact_reply(self, body)
        if q.endswith("/responses"): return responses_reply(self, body)
        if q.endswith("/chat/completions"): return chat_reply(self, body)
        if q.endswith("/messages/count_tokens"): return send_json(self, {"input_tokens": FAKE_INPUT})
        if q.endswith("/messages"): return anthropic_reply(self, body)
        if ":streamGenerateContent" in q: return gemini_reply(self, body, True)
        if ":generateContent" in q: return gemini_reply(self, body, False)
        if ":countTokens" in q: return send_json(self, {"totalTokens": FAKE_INPUT})
        send_json(self, {})

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 18080
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
