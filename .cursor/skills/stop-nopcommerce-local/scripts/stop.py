#!/usr/bin/env python3
"""Stop a locally running nopCommerce site.

Idempotent: if nothing matching Nop.Web / the compose stack is running, exit 0.

Usage:
  python3 stop.py
  python3 stop.py --dry-run
  python3 stop.py --repo /path/to/nopCommerce
  python3 stop.py --json

Does not stop Homebrew/system PostgreSQL. Does not kill processes whose
command line is not Nop.Web / this repo's compose containers.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time

COMPOSE_FILE = "postgresql-docker-compose.yml"
COMPOSE_CONTAINERS = frozenset({"nopcommerce", "nopcommerce_postgres_server"})
NOP_MARKERS = ("nop.web",)
DOTNET_NOP_MARKERS = ("nop.web", "nopcommerce")
BLOCKLIST = ("postgres", "psql", "com.docker", "docker desktop", "cursor")

IDLE = "idle"
STOP_DOTNET = "stop-dotnet"
STOP_COMPOSE = "stop-compose"
STOP_BOTH = "stop-both"


def is_nop_web_cmd(cmdline: str) -> bool:
    return is_nop_web_process_cmd(cmdline, cwd="")


def is_nop_web_process_cmd(cmdline: str, cwd: str = "") -> bool:
    lower = (cmdline or "").lower()
    cwd_l = (cwd or "").lower()
    if any(b in lower for b in BLOCKLIST):
        return False
    if any(m in lower for m in NOP_MARKERS):
        return True
    if "dotnet" in lower and any(m in lower for m in DOTNET_NOP_MARKERS):
        return True
    if "dotnet" in lower and "nop.web" in cwd_l:
        return True
    return False


def is_nop_compose_container(name: str) -> bool:
    return name in COMPOSE_CONTAINERS


def plan(dotnet_pids: list[int], compose_up: bool) -> dict:
    pids = sorted(set(p for p in dotnet_pids if p))
    if pids and compose_up:
        return {"action": STOP_BOTH, "pids": pids, "compose": True}
    if pids:
        return {"action": STOP_DOTNET, "pids": pids, "compose": False}
    if compose_up:
        return {"action": STOP_COMPOSE, "pids": [], "compose": True}
    return {"action": IDLE, "pids": [], "compose": False}


def find_repo_root(start: str | None = None) -> str:
    here = os.path.abspath(start or os.getcwd())
    candidate = here
    while True:
        if os.path.isfile(os.path.join(candidate, "global.json")) and os.path.isfile(
            os.path.join(candidate, COMPOSE_FILE)
        ):
            return candidate
        parent = os.path.dirname(candidate)
        if parent == candidate:
            return here
        candidate = parent


def _ps_command(pid: int) -> str:
    try:
        result = subprocess.run(
            ["ps", "-p", str(pid), "-o", "command="],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip()


def _ps_cwd(pid: int) -> str:
    try:
        result = subprocess.run(
            ["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    for line in result.stdout.splitlines():
        if line.startswith("n"):
            return line[1:]
    return ""


def _listeners(ports: list[int]) -> list[int]:
    pids: set[int] = set()
    for port in ports:
        try:
            result = subprocess.run(
                ["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"],
                capture_output=True,
                text=True,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        for line in result.stdout.split():
            if line.isdigit():
                pids.add(int(line))
    return sorted(pids)


def _pgrep_nop_web() -> list[int]:
    pids: set[int] = set()
    try:
        result = subprocess.run(
            ["pgrep", "-fl", "Nop.Web"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    for line in result.stdout.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[0].isdigit() and is_nop_web_cmd(parts[1]):
            pids.add(int(parts[0]))
    return sorted(pids)


def find_dotnet_pids() -> list[int]:
    pids: set[int] = set()
    for pid in _listeners([5000, 5001]) + _pgrep_nop_web():
        if is_nop_web_process_cmd(_ps_command(pid), cwd=_ps_cwd(pid)):
            pids.add(pid)
    return sorted(pids)


def compose_is_up(repo_root: str) -> bool:
    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    if result.returncode != 0:
        return False
    names = {n.strip() for n in result.stdout.splitlines() if n.strip()}
    return any(is_nop_compose_container(n) for n in names)


def _terminate(pids: list[int], wait_s: float = 8.0) -> list[int]:
    stopped: list[int] = []
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            stopped.append(pid)
            continue
        except PermissionError:
            continue
    deadline = time.time() + wait_s
    remaining = set(pids)
    while remaining and time.time() < deadline:
        alive = set()
        for pid in remaining:
            try:
                os.kill(pid, 0)
                alive.add(pid)
            except ProcessLookupError:
                stopped.append(pid)
            except PermissionError:
                alive.add(pid)
        remaining = alive
        if remaining:
            time.sleep(0.2)
    for pid in list(remaining):
        try:
            os.kill(pid, signal.SIGKILL)
            time.sleep(0.1)
            os.kill(pid, 0)
        except ProcessLookupError:
            stopped.append(pid)
        except PermissionError:
            pass
    return sorted(set(stopped))


def stop_compose(repo_root: str) -> bool:
    compose = os.path.join(repo_root, COMPOSE_FILE)
    try:
        result = subprocess.run(
            ["docker", "compose", "-f", compose, "stop"],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def stop(repo_root: str, dry_run: bool = False) -> dict:
    pids = find_dotnet_pids()
    compose_up = compose_is_up(repo_root)
    decided = plan(pids, compose_up)
    result = {
        "action": decided["action"],
        "pids": decided["pids"],
        "compose": decided["compose"],
        "stopped_pids": [],
        "stopped_compose": False,
        "dry_run": dry_run,
    }
    if dry_run:
        return result
    if decided["pids"]:
        result["stopped_pids"] = _terminate(decided["pids"])
    if decided["compose"]:
        result["stopped_compose"] = stop_compose(repo_root)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="nopCommerce repo root")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan; do not signal processes")
    args = parser.parse_args(argv)

    repo = find_repo_root(args.repo)
    info = stop(repo, dry_run=args.dry_run)
    if args.json:
        print(json.dumps(info, indent=2))
        return 0
    if info["action"] == IDLE:
        print("not running")
        return 0
    if info.get("dry_run"):
        print("dry-run " + info["action"])
        if info["pids"]:
            print("would stop pids: " + ",".join(str(p) for p in info["pids"]))
        if info["compose"]:
            print(f"would stop docker compose -f {COMPOSE_FILE}")
        return 0
    if info["stopped_pids"]:
        print("stopped pids: " + ",".join(str(p) for p in info["stopped_pids"]))
    if info["stopped_compose"]:
        print(f"stopped docker compose -f {COMPOSE_FILE}")
    if info["action"] != IDLE and not info["stopped_pids"] and not info["stopped_compose"]:
        print("matched a nopCommerce process but could not stop it", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
