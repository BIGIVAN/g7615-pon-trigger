#!/usr/bin/env python3
"""Trigger PON re-registration on the G7615 (raw socket, FOREGROUND only).
Backgrounded telnet runs fail 9/9 on this device; foreground runs work 2/2.
Uses SN suffix + auth code from env vars (no LOID, no hardcoded secrets). Run via SSH in the foreground.
"""
import socket
import sys
import time

HOST = "192.168.1.1"
# Secrets are NEVER hardcoded here. Set them as environment variables:
#   G7615_SN_SUFFIX — e.g. <SN_SUFFIX> (your ONT serial suffix)
#   G7615_AUTH_CODE — e.g. <AUTH_CODE> (your registration auth code)
#   G7615_TELNET_PASS — telnet password for root
import os
SN_SUFFIX = os.environ.get("G7615_SN_SUFFIX", "")
AUTH_CODE = os.environ.get("G7615_AUTH_CODE", "")
TELNET_PASS = os.environ.get("G7615_TELNET_PASS", "")
if not SN_SUFFIX or not AUTH_CODE or not TELNET_PASS:
    print("Missing env: set G7615_SN_SUFFIX, G7615_AUTH_CODE, G7615_TELNET_PASS", flush=True)
    sys.exit(1)


def recv_until(s, needle, timeout=8):
    s.settimeout(timeout)
    buf = b""
    try:
        while needle not in buf:
            chunk = s.recv(4096)
            if not chunk:
                break
            buf += chunk
    except socket.timeout:
        pass
    return buf


def run_cmd(s, cmd, wait=2):
    print(f"\n--- $ {cmd} ---", flush=True)
    s.sendall(cmd.encode() + b"\n")
    time.sleep(wait)
    s.settimeout(0.5)
    out = b""
    try:
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            out += chunk
    except socket.timeout:
        pass
    text = out.decode("utf-8", errors="ignore")
    print(text, flush=True)
    return text


s = socket.socket()
s.settimeout(10)
s.connect((HOST, 23))
recv_until(s, b"G7615", timeout=5)
time.sleep(0.5)
s.sendall(b"root\n")
resp = recv_until(s, b"Password:", timeout=6)
if b"Password:" not in resp:
    print("NO PASSWORD PROMPT", flush=True)
    sys.exit(1)
s.sendall((TELNET_PASS + "\n").encode())
resp2 = recv_until(s, b"#", timeout=6)
if b"#" not in resp2:
    print("NO SHELL PROMPT", flush=True)
    sys.exit(1)
print("=== login OK ===", flush=True)
run_cmd(s, "gpontest -gstate", 1)
run_cmd(s, "gpontest -sreginfo_xg ZTEG " + SN_SUFFIX + " " + AUTH_CODE, 2)
print("... waiting 25s for PON registration ...", flush=True)
time.sleep(25)
state = run_cmd(s, "gpontest -gstate", 1)
s.sendall(b"exit\n")
s.close()
print("PON O5" if "O5" in state else "PON NOT O5", flush=True)
print("TRIGGER DONE", flush=True)
