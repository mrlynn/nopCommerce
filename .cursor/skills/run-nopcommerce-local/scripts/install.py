#!/usr/bin/env python3
"""Complete the nopCommerce first-run installer over HTTP.

Idempotent: if the site is already installed, exits 0 without posting.

Usage:
  python3 install.py
  python3 install.py --base-url http://localhost:5000
  python3 install.py --admin-email admin@yourStore.com --admin-password 'Admin123!'
"""
from __future__ import annotations

import argparse
import getpass
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar

TOKEN_RE = [
    re.compile(r'name=["\']__RequestVerificationToken["\'][^>]*value=["\']([^"\']+)'),
    re.compile(r'value=["\']([^"\']+)["\'][^>]*name=["\']__RequestVerificationToken["\']'),
]
ERROR_RE = re.compile(
    r'class="[^"]*(?:message-error|validation-summary-errors)[^"]*"[^>]*>(.*?)</div>',
    re.DOTALL | re.IGNORECASE,
)
LI_RE = re.compile(r"<li>(.*?)</li>", re.DOTALL | re.IGNORECASE)

DEFAULT_ADMIN_EMAIL = "admin@yourStore.com"
DEFAULT_ADMIN_PASSWORD = "Admin123!"
POSTGRESQL = "3"


def is_install_page(html: str) -> bool:
    return "installation-form" in html or 'name="AdminPassword"' in html


def extract_token(html: str) -> str:
    for rx in TOKEN_RE:
        match = rx.search(html)
        if match:
            return match.group(1)
    raise ValueError("No antiforgery token on the install page")


def build_form(
    token: str,
    username: str,
    admin_email: str,
    admin_password: str,
    database: str = "nopcommerce",
    server: str = "localhost",
    sample_data: bool = True,
    password: str | None = None,
) -> dict[str, str]:
    parts = [f"Host={server}", f"Database={database}", f"Username={username}"]
    if password:
        parts.append(f"Password={password}")
    return {
        "__RequestVerificationToken": token,
        "AdminEmail": admin_email,
        "AdminPassword": admin_password,
        "ConfirmPassword": admin_password,
        "DataProvider": POSTGRESQL,
        "ConnectionStringRaw": "true",
        "ConnectionString": ";".join(parts),
        "CreateDatabaseIfNotExists": "true",
        "InstallSampleData": "true" if sample_data else "false",
        "SubscribeNewsletters": "false",
        "InstallRegionalResources": "true",
        "Country": "US-en-US",
    }


def _opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))


def fetch(opener: urllib.request.OpenerDirector, url: str, data: dict | None = None, timeout: int = 30) -> str:
    body = None
    headers = {"User-Agent": "run-nopcommerce-local/1.0"}
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, headers=headers)
    with opener.open(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def wait_for_http(opener: urllib.request.OpenerDirector, url: str, timeout_s: int = 180) -> str:
    deadline = time.time() + timeout_s
    last_err = None
    while time.time() < deadline:
        try:
            return fetch(opener, url)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last_err = exc
            time.sleep(2)
    raise SystemExit(f"Timed out waiting for {url}: {last_err}")


def validation_errors(html: str) -> list[str]:
    errors = []
    for block in ERROR_RE.findall(html):
        items = LI_RE.findall(block)
        if items:
            errors.extend(re.sub(r"<[^>]+>", "", i).strip() for i in items)
        else:
            text = re.sub(r"<[^>]+>", "", block).strip()
            if text:
                errors.append(text)
    return [e for e in errors if e]


def install(
    base_url: str,
    username: str,
    admin_email: str,
    admin_password: str,
    database: str,
    sample_data: bool,
    db_password: str | None,
    wait_s: int,
) -> str:
    base = base_url.rstrip("/")
    install_url = f"{base}/install"
    opener = _opener()

    html = wait_for_http(opener, install_url, timeout_s=wait_s)
    if not is_install_page(html):
        print("already installed")
        print(f"storefront: {base}/")
        print(f"admin: {base}/Admin")
        return "already-installed"

    form = build_form(
        token=extract_token(html),
        username=username,
        admin_email=admin_email,
        admin_password=admin_password,
        database=database,
        sample_data=sample_data,
        password=db_password,
    )
    print("posting installer (this can take several minutes)...")
    try:
        result = fetch(opener, install_url, data=form, timeout=600)
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Installer HTTP {exc.code}: {exc.reason}") from exc

    if is_install_page(result):
        errs = validation_errors(result)
        detail = "; ".join(errs) if errs else "install page returned again"
        raise SystemExit(f"Setup failed: {detail}")

    try:
        fetch(opener, f"{install_url}/restartapplication", timeout=30)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        pass

    html = wait_for_http(opener, f"{base}/", timeout_s=wait_s)
    if is_install_page(html):
        raise SystemExit("Installer finished but the site still shows the wizard")

    print("installed")
    print(f"storefront: {base}/")
    print(f"admin: {base}/Admin")
    print(f"admin_email: {admin_email}")
    print(f"admin_password: {admin_password}")
    return "installed"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=os.environ.get("NOP_URL", "http://localhost:5000"))
    parser.add_argument("--admin-email", default=DEFAULT_ADMIN_EMAIL)
    parser.add_argument("--admin-password", default=DEFAULT_ADMIN_PASSWORD)
    parser.add_argument("--username", default=getpass.getuser())
    parser.add_argument("--database", default="nopcommerce")
    parser.add_argument("--db-password", default="", help="Postgres password; omit for Homebrew trust")
    parser.add_argument("--no-sample-data", action="store_true")
    parser.add_argument("--wait-seconds", type=int, default=180)
    args = parser.parse_args(argv)

    install(
        base_url=args.base_url,
        username=args.username,
        admin_email=args.admin_email,
        admin_password=args.admin_password,
        database=args.database,
        sample_data=not args.no_sample_data,
        db_password=args.db_password or None,
        wait_s=args.wait_seconds,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
