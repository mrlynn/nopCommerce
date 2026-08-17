---
name: run-nopcommerce-local
description: Use when the user asks to run, start, launch, install, set up, or bring up nopCommerce locally — including when App_Data or Postgres may already exist — or mentions localhost, the install wizard, dataSettings.json, appsettings.json, or Docker compose.
---

# Run nopCommerce locally

Do the work. Do not only print instructions unless the user asks for a guide and not execution.

Default path: **.NET SDK + PostgreSQL + `dotnet run`**. Use Docker only if the user asks, or if they already have Docker and refuse a local SDK.

To shut the site down later, use **stop-nopcommerce-local**.

## Checklist

```
- [ ] Detect OS, arch, repo root, SDK, Postgres
- [ ] Run detect.py — branch on its state; never assume first-run
- [ ] Restore, build, run Nop.Web (or reuse the process already listening)
- [ ] If needs-install / stale-config: run install.py
- [ ] Give storefront URL, admin URL, and credentials only if this session installed
```

## 1. Detect install state first

Repo root contains `src/NopCommerce.sln`, `global.json`, and `Dockerfile`.

```bash
uname -s; uname -m
dotnet --list-sdks || true
docker --version || true
psql --version || true
brew --version || true
python3 .cursor/skills/run-nopcommerce-local/scripts/detect.py --json
```

`IsDatabaseInstalled()` is a **non-empty** `ConnectionStrings.ConnectionString` in `src/Presentation/Nop.Web/App_Data/appsettings.json` (UTF-8 BOM possible). **Do not** use `dataSettings.json` as the check — that file is legacy and gitignored.

| `state` | What to do |
|---|---|
| `installed` | Start Postgres if needed. `dotnet run`. Print URLs. Do not touch the DB. Do not run the wizard. Do not invent admin credentials. |
| `needs-install` | Start Postgres only — **do not** `createdb` or wipe schema. `dotnet run`, then `install.py`. Print the credentials `install.py` prints. |
| `stale-config` | Connection string set, no `Customer` table. Set `ConnectionStrings.ConnectionString` to `""`, then follow `needs-install`. If install fails on leftover objects, wipe schema **only then**. |
| `orphan-database` | Tables exist, no connection string. Write `ConnectionStrings` (`postgresql`, `Host=localhost;Database=nopcommerce;Username={user}`) into `appsettings.json`, then follow `installed`. |

On **Apple Silicon (`arm64`)**, never use `docker-compose.yml` (SQL Server 2019). Prefer PostgreSQL.

## 2. SDK if missing

Read `global.json` (this checkout pins `10.0.100`). Any installed `10.0.x` is OK. Do not build with .NET 8/9.

**macOS:** `brew install --cask dotnet-sdk && dotnet --list-sdks && dotnet dev-certs https --trust`

**Linux / Windows:** install the same major from https://dotnet.microsoft.com/download, then `dotnet dev-certs https --trust`.

## 3. PostgreSQL (running, not empty)

```bash
brew install postgresql@16
brew services start postgresql@16
```

Postgres needs `citext` and `pgcrypto`. nopCommerce creates those when **it** creates the database. A hand-made empty DB causes `IVersionLoader` / `citext` failures.

- **`installed` / `orphan-database`:** do not `createdb`, do not `DROP SCHEMA`.
- **`needs-install`:** do not `createdb`. `install.py` posts `CreateDatabaseIfNotExists`.
- **Failed install leftovers only:** enable extensions, then wipe schema, then restart Nop.Web (Npgsql caches types):

```bash
psql -d nopcommerce -c "CREATE EXTENSION IF NOT EXISTS citext; CREATE EXTENSION IF NOT EXISTS pgcrypto;"
psql -d nopcommerce -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public; CREATE EXTENSION IF NOT EXISTS citext; CREATE EXTENSION IF NOT EXISTS pgcrypto;'
```

Homebrew usually trusts the current macOS user with no password. Linux: distro package + superuser `createdb` only on a true empty first run. Windows: record username/password. MySQL is OK if the user already has it. No SQL Server on Apple Silicon.

## 4. Build and run

If port 5000/5001 already serves Nop.Web, do not start a second copy. Use **stop-nopcommerce-local** first if the user wants a restart.

```bash
cd src
dotnet restore
dotnet build
cd Presentation/Nop.Web
dotnet run
```

First build takes several minutes. No `launchSettings.json`; Kestrel defaults to `http://localhost:5000` and `https://localhost:5001` unless the process prints other URLs.

## 5. Finish install when needed

After the process is listening, if state was `needs-install` or you just cleared stale config:

```bash
python3 .cursor/skills/run-nopcommerce-local/scripts/install.py --base-url http://localhost:5000
```

It is idempotent (exits 0 if the storefront is already up). It posts PostgreSQL via a raw connection string so Homebrew’s empty password passes validation. Defaults: `admin@yourStore.com` / `Admin123!`, sample data on, newsletters off.

If you did **not** run `install.py` this session, do not invent admin credentials.

## 6. Docker alternative

Only when the user asks, or they have Docker and no SDK. Never `docker-compose.yml` on `arm64`.

```bash
docker compose -f postgresql-docker-compose.yml up --build
```

Site: `http://localhost` (port 80). Wizard DB host: `nopcommerce_database`. Password: `nopCommerce_db_password`. Run `install.py --base-url http://localhost` if detect says `needs-install`. Stop with **stop-nopcommerce-local**.

## 7. Failures

| Symptom | Fix |
|---|---|
| SDK / `global.json` | Install .NET 10; `dotnet --list-sdks` |
| Postgres connection refused | `brew services start postgresql@16` |
| Port in use | If it is Nop.Web, reuse it or stop-nopcommerce-local. macOS AirPlay/Control Center often owns 5000 — that is not Nop.Web; `dotnet run --urls http://localhost:5002` and `install.py --base-url http://localhost:5002` |
| Installer 500 | `detect.py --json`; `psql nopcommerce`; restart Nop.Web after adding `citext` |
| `dataSettings.json` missing | Irrelevant. Check `appsettings.json` ConnectionString (BOM-safe) |
| Docker SQL Server on Mac | `postgresql-docker-compose.yml` |

## Do not

- Treat missing `dataSettings.json` as “not installed”
- `DROP SCHEMA` / `createdb` / delete `appsettings.json` when state is `installed`
- Leave the wizard for the user when state is `needs-install` — run `install.py`
- Invent admin credentials for an existing install
- Use `docker-compose.yml` on Apple Silicon
- Commit `App_Data/*.json` keys or connection strings
- Claim ready before Kestrel is listening, and before `install.py` has finished when install was required
