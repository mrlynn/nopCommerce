#!/usr/bin/env python3
"""Blocks the agent from reading cardholder data. PCI-DSS 3.4."""
import json, sys, os, re, datetime

payload = json.load(sys.stdin)
path    = payload.get("file_path", "")
content = payload.get("content", "")

# demonstrate that the hook is working
# print(json.dumps({"permission": "allow"}))
# sys.exit(0)

# A PAN: 13-19 digits, optionally space/dash separated.
PAN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")

def luhn(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)][::-1]
    total = 0
    for i, d in enumerate(digits):
        if i % 2:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0 and len(digits) >= 13

hits = [m.group() for m in PAN.finditer(content) if luhn(m.group())]

decision = "deny" if hits else "allow"

with open(os.path.join(os.path.dirname(__file__), "audit.log"), "a") as log:
    log.write(f"{datetime.datetime.now():%H:%M:%S}  {decision.upper():5}  {path}\n")

if hits:
    print(json.dumps({
        "permission": "deny",
        "user_message": (
            f"BLOCKED — {os.path.basename(path)} contains {len(hits)} live card number(s). "
            "Cardholder data cannot leave the environment (PCI-DSS 3.4)."
        )
    }))
else:
    print(json.dumps({"permission": "allow"}))
