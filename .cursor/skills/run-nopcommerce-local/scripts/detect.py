#!/usr/bin/env python3
"""Detect whether this nopCommerce checkout is already installed.

Usage:
  python3 detect.py
  python3 detect.py --repo /path/to/nopCommerce
  python3 detect.py --json

Exit codes:
  0  installed
  1  needs-install
  2  stale-config (connection string present, database empty/missing)
  3  orphan-database (tables exist, no connection string)

Do not create, drop, or wipe a database. This script is read-only.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

INSTALLED = "installed"
NEEDS_INSTALL = "needs-install"
STALE_CONFIG = "stale-config"
ORPHAN_DATABASE = "orphan-database"

EXIT_CODES = {
    INSTALLED: 0,
    NEEDS_INSTALL: 1,
    STALE_CONFIG: 2,
    ORPHAN_DATABASE: 3,
}

DEFAULT_DB = "nopcommerce"

APPSETTINGS = "appsettings.json"
DATASETTINGS = "dataSettings.json"


def classify(has_connection_string: bool, has_customer_table: bool | None) -> str:
    if has_connection_string:
        if has_customer_table is False:
            return STALE_CONFIG
        return INSTALLED
    if has_customer_table is True:
        return ORPHAN_DATABASE
    return NEEDS_INSTALL


def _read_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _nonempty(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def has_connection_string(app_data_dir: str) -> bool:
    appsettings = _read_json(os.path.join(app_data_dir, APPSETTINGS))
    cs = (appsettings.get("ConnectionStrings") or {}).get("ConnectionString")
    if _nonempty(cs):
        return True

    legacy = _read_json(os.path.join(app_data_dir, DATASETTINGS))
    return _nonempty(legacy.get("DataConnectionString") or legacy.get("ConnectionString"))


def parse_probe_output(stdout: str) -> bool:
    token = (stdout or "").strip().splitlines()
    if not token:
        return False
    return token[-1].lower() in {"t", "true", "1"}


def probe_customer_table(database: str = DEFAULT_DB) -> bool | None:
    sql = (
        "SELECT EXISTS ("
        " SELECT 1 FROM information_schema.tables"
        " WHERE table_schema = 'public'"
        " AND table_name IN ('Customer', 'customer')"
        ");"
    )
    try:
        result = subprocess.run(
            ["psql", "-d", database, "-tAc", sql],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return parse_probe_output(result.stdout)


def find_repo_root(start: str | None = None) -> str:
    here = os.path.abspath(start or os.getcwd())
    candidate = here
    while True:
        if os.path.isfile(os.path.join(candidate, "global.json")) and os.path.isfile(
            os.path.join(candidate, "src", "NopCommerce.sln")
        ):
            return candidate
        parent = os.path.dirname(candidate)
        if parent == candidate:
            return here
        candidate = parent


def app_data_dir(repo_root: str) -> str:
    return os.path.join(repo_root, "src", "Presentation", "Nop.Web", "App_Data")


def detect(repo_root: str, database: str = DEFAULT_DB) -> dict:
    app_data = app_data_dir(repo_root)
    has_cs = has_connection_string(app_data)
    has_tables = probe_customer_table(database)
    state = classify(has_cs, has_tables)
    return {
        "state": state,
        "repo_root": repo_root,
        "app_data": app_data,
        "has_connection_string": has_cs,
        "has_customer_table": has_tables,
        "database": database,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="nopCommerce repo root")
    parser.add_argument("--database", default=DEFAULT_DB)
    parser.add_argument("--json", action="store_true", help="Print JSON instead of one line")
    args = parser.parse_args(argv)

    info = detect(find_repo_root(args.repo), args.database)
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        print(info["state"])
        print(
            f"connection_string={info['has_connection_string']} "
            f"customer_table={info['has_customer_table']}",
            file=sys.stderr,
        )
    return EXIT_CODES[info["state"]]


if __name__ == "__main__":
    sys.exit(main())
