#!/usr/bin/env python3
"""Outbound sink: HTTP(S)_PROXY target on 127.0.0.1:18899. Logs CONNECT/requests to logs/sink.jsonl and refuses them (never dials out)."""
import socketserver, json, time, os
LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "sink.jsonl")
class H(socketserver.StreamRequestHandler):
    def handle(self):
        line = self.rfile.readline(4096).decode(errors="replace").strip()
        with open(LOG, "a") as f: f.write(json.dumps({"t": time.time(), "req": line}) + "\n")
        self.wfile.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
S(("127.0.0.1", 18899), H).serve_forever()
