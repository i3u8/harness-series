#!/usr/bin/env python3
"""ptyrun.py <ver> <case> <token|-> [pi args...]
Runs interactive pi in a real pty (110x32) with OSC7577_TOKEN set, drives a short script, saves raw output
to logs/pty-<case>.raw and decoded OSC 7577 reports to logs/osc-<case>.txt."""
import os, pty, sys, time, select, re, hashlib, base64, subprocess, json, fcntl, termios, struct, signal
W = "/workspace/harness-series/2026-12-02"
ver, case, token, args = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
end = os.environ.get("END", "quit")   # quit | hup
subprocess.run(["bash", "-c", f"rm -rf {W}/sb/{case}; source {W}/env.sh {ver} {case} && python3 {W}/mkcfg.py $PI_CODING_AGENT_DIR"], check=True)
envtxt = subprocess.run(["bash", "-c", f"source {W}/env.sh {ver} {case} >/dev/null && env -0"], capture_output=True).stdout
env = dict(kv.split("=", 1) for kv in envtxt.decode().split("\0") if "=" in kv)
if token != "-": env["OSC7577_TOKEN"] = token
pid, fd = pty.fork()
if pid == 0:
    os.chdir(os.environ.get("CWD", f"{W}/proj")); os.execvpe("pi", ["pi"] + args, env)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 32, 110, 0, 0))
out = bytearray()
def pump(sec):
    t = time.time() + sec
    while time.time() < t:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try: out.extend(os.read(fd, 65536))
            except OSError: return
def send(s): os.write(fd, s.encode() if isinstance(s, str) else s)
pump(6); send("\r")                      # trust prompt -> Trust
pump(4); send("hello from pty\r")        # first message -> session file exists
pump(6); send("CALLBASH: env | grep -c OSC7577_TOKEN; echo TOKEN_IN_CHILD=${OSC7577_TOKEN:-absent}\r")
pump(8)
if end == "hup":
    os.kill(pid, signal.SIGHUP); pump(3)
else:
    send("\x04"); pump(2); send("\x04"); pump(3)
try: os.kill(pid, 9)
except Exception: pass
open(f"{W}/logs/pty-{case}.raw", "wb").write(bytes(out))
lines = []
for m in re.finditer(rb"\x1b\]7577;(.*?)(?:\x1b\\|\x07)", bytes(out)):
    body = m.group(1).decode()
    parts = body.split(":")
    mac = parts[-1].split("=", 1)[1]; signed = ":".join(parts[:-1])
    ok = hashlib.sha256(f"{signed}:{token}".encode()).hexdigest() == mac
    dec = []
    for p in parts[:-1]:
        k, v = p.split("=", 1)
        if k == "argv": v = json.dumps([base64.b64decode(x).decode() for x in v.split(",")])
        elif k == "cwd": v = base64.b64decode(v).decode()
        dec.append(f"{k}={v}")
    lines.append(f"OSC 7577 [{'mac ok' if ok else 'MAC MISMATCH'}] " + "  ".join(dec))
tail = re.findall(rb"pi --[^\r\n\x1b]*", bytes(out))
open(f"{W}/logs/osc-{case}.txt", "w").write("\n".join(lines) + "\n--- exit hint: " + (tail[-1].decode() if tail else "") + "\n")
print(f"{case}: {len(lines)} OSC 7577 reports"); print("\n".join(lines))
print("--- exit hint:", tail[-1].decode() if tail else None)
