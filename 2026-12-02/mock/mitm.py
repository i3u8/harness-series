#!/usr/bin/env python3
"""Local logging proxy for tests. CONNECT is terminated locally with a cert from a throwaway CA (ca.pem),
the inner HTTP request is logged and answered with 204. Nothing is forwarded off the box."""
import socket, ssl, threading, json, time, os, subprocess, sys
PORT = int(os.environ.get("MITM_PORT", "18888")); LOG = os.environ.get("MITM_LOG", "mitm.jsonl")
D = os.path.dirname(os.path.abspath(__file__)); CERTS = os.path.join(D, "certs"); os.makedirs(CERTS, exist_ok=True)
lock = threading.Lock()
def cert_for(host):
    crt, key = f"{CERTS}/{host}.pem", f"{CERTS}/{host}.key"
    with lock:
        if not os.path.exists(crt):
            ext = f"{CERTS}/{host}.ext"; open(ext, "w").write(f"subjectAltName=DNS:{host}\n")
            subprocess.run(["openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", key, "-out", f"{CERTS}/{host}.csr", "-subj", f"/CN={host}"], check=True, capture_output=True)
            subprocess.run(["openssl", "x509", "-req", "-in", f"{CERTS}/{host}.csr", "-CA", f"{D}/ca.pem", "-CAkey", f"{D}/ca.key", "-CAcreateserial", "-out", crt, "-days", "30", "-extfile", ext], check=True, capture_output=True)
    return crt, key
def log(o):
    o["t"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with lock, open(LOG, "a") as f: f.write(json.dumps(o) + "\n")
def read_head(s):
    buf = b""
    while b"\r\n\r\n" not in buf:
        c = s.recv(4096)
        if not c: break
        buf += c
    return buf
def handle(c):
    try:
        head = read_head(c); line = head.split(b"\r\n")[0].decode(errors="replace")
        meth, target = line.split(" ")[:2]
        tag = ""
        for l in head.decode(errors="replace").split("\r\n"):
            if l.lower().startswith("proxy-authorization:"):
                import base64
                try: tag = base64.b64decode(l.split()[-1]).decode().split(":")[0]
                except Exception: tag = "?"
        if meth == "CONNECT":
            host = target.split(":")[0]; c.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(*cert_for(host))
            t = ctx.wrap_socket(c, server_side=True)
            inner = read_head(t); lines = inner.decode(errors="replace").split("\r\n")
            hdrs = {l.split(":", 1)[0]: l.split(":", 1)[1].strip() for l in lines[1:] if ":" in l and l.split(":",1)[0].lower() not in ("authorization", "x-api-key")}
            log({"case": tag, "via": "CONNECT", "host": host, "request": lines[0], "user-agent": hdrs.get("user-agent") or hdrs.get("User-Agent")})
            t.sendall(b"HTTP/1.1 204 No Content\r\ncontent-length: 0\r\nconnection: close\r\n\r\n"); t.close()
        else:
            log({"via": "plain", "request": line}); c.sendall(b"HTTP/1.1 204 No Content\r\ncontent-length: 0\r\n\r\n"); c.close()
    except Exception as e:
        log({"error": repr(e)}); c.close()
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", PORT)); s.listen(50)
while True:
    c, _ = s.accept(); threading.Thread(target=handle, args=(c,), daemon=True).start()
