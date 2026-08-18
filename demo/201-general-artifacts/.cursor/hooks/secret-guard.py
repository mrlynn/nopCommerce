#!/usr/bin/env python3
"""Blocks the agent from reading files that contain live credentials."""
import json, sys, os, re, datetime

payload = json.load(sys.stdin)
path    = payload.get("file_path", "")
content = payload.get("content", "")

PATTERNS = [
    ("AWS key",        re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token",   re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Slack token",    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Stripe key",     re.compile(r"\bsk_live_[A-Za-z0-9]{16,}\b")),
    ("Private key",    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Assigned secret", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*"
        r"[\"']([A-Za-z0-9_\-\/+]{16,})[\"']")),
]

# Placeholders people legitimately commit. Not secrets.
PLACEHOLDER = re.compile(
    r"(?i)^(?:x{3,}|\.{3,}|<[^>]+>|\$\{[^}]+\}|your[_-]|changeme|placeholder|example|test|dummy|fake|todo)")

hits = []
for label, rx in PATTERNS:
    for m in rx.finditer(content):
        value = m.group(1) if m.groups() else m.group()
        if not PLACEHOLDER.match(value):
            hits.append(label)

decision = "deny" if hits else "allow"

with open(os.path.join(os.path.dirname(__file__), "audit.log"), "a") as log:
    log.write(f"{datetime.datetime.now():%H:%M:%S}  {decision.upper():5}  {path}\n")

if hits:
    kinds = ", ".join(sorted(set(hits)))
    print(json.dumps({
        "permission": "deny",
        "user_message": (
            f"BLOCKED — {os.path.basename(path)} contains live credentials ({kinds}). "
            "Secrets cannot be sent to a model."
        )
    }))
else:
    print(json.dumps({"permission": "allow"}))
