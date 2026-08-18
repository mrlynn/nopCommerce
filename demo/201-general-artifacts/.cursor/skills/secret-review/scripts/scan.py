#!/usr/bin/env python3
"""Flags credential exposure. Usage: scan.py [path]  (default: git diff HEAD)"""
import re, subprocess, sys, os

SECRET = r"(?:api[_-]?key|secret|password|passwd|token|credential)"

CHECKS = [
    ("HARDCODED", re.compile(r"(?i)\b" + SECRET + r"\b\s*[:=]\s*[\"'][A-Za-z0-9_\-\/+]{16,}[\"']"),
     "Credential assigned as a literal. Read it from the environment."),
    ("KEY-PATTERN", re.compile(r"\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{36,}\b"
                               r"|\bxox[baprs]-[A-Za-z0-9-]{10,}\b|\bsk_live_[A-Za-z0-9]{16,}\b"),
     "Live provider key found in source."),
    ("SECRET-IN-LOG", re.compile(r"(?i)console\.(?:log|error|warn|info)\s*\([^)]*\$\{[^}]*" + SECRET),
     "Credential interpolated into a log line."),
]

PLACEHOLDER = re.compile(r"(?i)(?:x{3,}|<[^>]+>|\$\{[^}]+\}|your[_-]|changeme|placeholder|example|dummy|fake)")
SKIP_DIRS = ("node_modules", "/dist/", "/build/", "/.git/", "/obj/", "/bin/")
EXTS = (".js", ".jsx", ".ts", ".tsx", ".py", ".rb", ".go", ".java", ".cs", ".env", ".yml", ".yaml", ".json")


def scan(path):
    if any(d in path.replace("\\", "/") for d in SKIP_DIRS):
        return []
    try:
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()
    except OSError:
        return []
    out = []
    for n, line in enumerate(lines, 1):
        for tag, rx, why in CHECKS:
            m = rx.search(line)
            if m and not PLACEHOLDER.search(m.group()):
                out.append((tag, path, n, line.strip()[:100], why))
    return out


def changed():
    for cmd in (["git", "diff", "--name-only", "HEAD"], ["git", "diff", "--name-only", "--cached"]):
        for f in subprocess.run(cmd, capture_output=True, text=True).stdout.split():
            if f.endswith(EXTS) and os.path.exists(f):
                yield f


t = sys.argv[1] if len(sys.argv) > 1 else None
if t and os.path.isdir(t):
    files = [os.path.join(r, f) for r, _, fs in os.walk(t) for f in fs
             if f.endswith(EXTS) and not any(d in r for d in SKIP_DIRS)]
elif t:
    files = [t]
else:
    files = sorted(set(changed()))

findings = [f for p in files for f in scan(p)]
print(f"Scanned {len(files)} file(s).\n")
if not findings:
    print("No credential exposure found.")
else:
    for tag, path, n, snip, why in findings:
        print(f"[{tag}] {path}:{n}\n    {snip}\n    -> {why}\n")
    print(f"{len(findings)} finding(s).")
