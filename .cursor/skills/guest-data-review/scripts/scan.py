#!/usr/bin/env python3
"""Flags guest-data exposure. Usage: scan.py [path-or-diff]  (default: git diff HEAD)"""
import re, subprocess, sys, os

PII = r"(?:Email|Username|FirstName|LastName|Phone|LastIpAddress)"

CHECKS = [
    ("CARDHOLDER", re.compile(r"\.(CardNumber|CardCvv2)\b"),
     "Full PAN or CVV referenced. Use MaskedCreditCardNumber."),
    ("PII-IN-LOG", re.compile(r"(?:Information|Warning|Error)Async\s*\(\s*\$\"[^\"]*\{[^}]*" + PII),
     "PII interpolated into a log message. Pass customer: instead."),
    ("PII-IN-EXCEPTION", re.compile(r"(?:throw new \w*Exception|NopException)\s*\(\s*\$\"[^\"]*\{[^}]*" + PII),
     "PII interpolated into an exception message."),
]

ALLOWED = ("Nop.Services/Payments/", "Nop.Core/Domain/Orders/Order.cs", "/Plugins/")


def scan(path):
    try:
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
    except OSError:
        return []
    if any(a in path.replace("\\", "/") for a in ALLOWED):
        return []
    out = []
    for n, line in enumerate(lines, 1):
        # Blank out plain (non-interpolated) string literals so localization keys
        # like "Admin.Orders.Fields.CardNumber" don't read as PAN access.
        code = re.sub(r'(?<!\$)"(?:[^"\\]|\\.)*"', '""', line)
        for tag, rx, why in CHECKS:
            target = code if tag == "CARDHOLDER" else line
            if rx.search(target):
                out.append((tag, path, n, line.strip()[:100], why))
    return out


def changed_files():
    for cmd in (["git", "diff", "--name-only", "HEAD"], ["git", "diff", "--name-only", "--cached"]):
        r = subprocess.run(cmd, capture_output=True, text=True)
        for f in r.stdout.split():
            if f.endswith((".cs", ".cshtml")) and os.path.exists(f):
                yield f


target = sys.argv[1] if len(sys.argv) > 1 else None
if target and os.path.isdir(target):
    files = [os.path.join(r, f) for r, _, fs in os.walk(target)
             for f in fs if f.endswith((".cs", ".cshtml")) and "obj/" not in r and "bin/" not in r]
elif target:
    files = [target]
else:
    files = sorted(set(changed_files()))

findings = [f for p in files for f in scan(p)]

print(f"Scanned {len(files)} file(s).\n")
if not findings:
    print("No guest-data exposure found.")
else:
    for tag, path, n, snippet, why in findings:
        print(f"[{tag}] {path}:{n}\n    {snippet}\n    -> {why}\n")
    print(f"{len(findings)} finding(s).")
