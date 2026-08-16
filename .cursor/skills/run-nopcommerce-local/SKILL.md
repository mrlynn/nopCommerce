---
name: run-nopcommerce-local
description: Brings this nopCommerce source checkout up on a local laptop. Detects OS/arch and installed tooling, installs the .NET SDK matching global.json plus PostgreSQL when missing, builds Nop.Web, and completes or explains the first-run installer. Use when the user asks to run, start, launch, install, set up, or bring up nopCommerce locally, or mentions localhost, Docker compose, the install wizard, or a local laptop.
---

# Run nopCommerce locally

Do the work. Do not only print instructions unless the user asks for a guide and not execution.

Default path: **.NET SDK + PostgreSQL + `dotnet run`**. Use Docker only if the user asks, or if they already have Docker and refuse a local SDK.

## Checklist

```
- [ ] Detect OS, arch, repo root, existing install
- [ ] Ensure .NET SDK matches global.json
- [ ] Ensure PostgreSQL is running with an empty database
- [ ] Restore, build, run Nop.Web
- [ ] Give storefront URL, admin URL, and wizard values
```

## 1. Detect the machine and repo

Repo root is the directory that contains `src/NopCommerce.sln`, `global.json`, and `Dockerfile`.

Run in parallel:

```bash
uname -s; uname -m
dotnet --list-sdks || true
docker --version || true
psql --version || true
brew --version || true
```

Read `global.json` for the required SDK (this checkout pins `10.0.100`). Treat any installed `10.0.x` as OK.

Check whether the site is already installed:

- `src/Presentation/Nop.Web/App_Data/dataSettings.json` exists → skip the wizard; just build and run
- That file missing → first-run installer will appear

On **Apple Silicon (`arm64`)**, never use the default `docker-compose.yml` (SQL Server 2019, `amd64`). Prefer PostgreSQL.

## 2. Install the .NET SDK if missing

**macOS (Homebrew):**

```bash
brew install --cask dotnet-sdk
dotnet --list-sdks
dotnet dev-certs https --trust
```

**Linux:** install the SDK major from `global.json` via the distro’s .NET package or https://dotnet.microsoft.com/download

**Windows:** install the same SDK from that download page, then:

```powershell
dotnet dev-certs https --trust
```

If `dotnet --list-sdks` has no matching major, stop and install it. Do not try to build with .NET 8/9 when `global.json` asks for 10.

## 3. Database (PostgreSQL)

PostgreSQL must have the `citext` and `pgcrypto` extensions. nopCommerce only creates those when **it** creates the database. A hand-made empty DB causes:

`Setup failed: An exception was thrown while activating ... IVersionLoader`

because FluentMigrator runs `ALTER TABLE "MigrationVersionInfo" ADD "Description" citext` and `citext` is missing.

**Preferred (macOS):** start Postgres only. Do **not** `createdb`. In the wizard, check **Create database if it does not exist**.

```bash
brew install postgresql@16
brew services start postgresql@16
```

**If the database already exists**, enable the extensions, then **restart Nop.Web** before retrying. Npgsql caches Postgres types on first connect; adding `citext` while the app is running causes:

`Setup failed: Reading as 'System.Object' is not supported for fields having DataTypeName '-.-'`

```bash
createdb nopcommerce || true
psql -d nopcommerce -c "CREATE EXTENSION IF NOT EXISTS citext; CREATE EXTENSION IF NOT EXISTS pgcrypto;"
# After a failed install, wipe leftover tables (keep the DB + extensions):
psql -d nopcommerce -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public; CREATE EXTENSION IF NOT EXISTS citext; CREATE EXTENSION IF NOT EXISTS pgcrypto;'
# Restart Nop.Web so Npgsql reloads types
```

Homebrew Postgres usually trusts the current macOS user on localhost with no password.

**Linux:** install `postgresql` from the distro, start the service, `createdb nopcommerce` (or equivalent) as a superuser.

**Windows:** install PostgreSQL, create database `nopcommerce`, and record the username/password for the wizard.

If the user already has MySQL and wants that instead, use MySQL. Do not introduce SQL Server on Apple Silicon.

## 4. Build and run from source

```bash
cd src
dotnet restore
dotnet build
cd Presentation/Nop.Web
dotnet run
```

The first build compiles the host plus bundled plugins and can take several minutes. This project has no `launchSettings.json`; Kestrel defaults to `http://localhost:5000` and `https://localhost:5001` unless the process prints other URLs.

If `dotnet run` is blocked on a long build, wait for it. Do not start a second copy on the same ports.

## 5. First-run installer

If `dataSettings.json` is missing, open the printed HTTP URL. Wizard values for the default Homebrew Postgres path:

| Field | Value |
|---|---|
| Database | PostgreSQL |
| Server | `localhost` |
| Database name | `nopcommerce` |
| Username | current OS username |
| Password | empty on local Homebrew; otherwise the password you set |
| Create database if it does not exist | checked |
| Sample data | checked unless the user said otherwise |

After install:

- Storefront: the same base URL
- Admin: `{base}/Admin` with the email/password from the wizard

Do not invent admin credentials. If you did not run the wizard, tell the user they must complete it in the browser.

## 6. Docker alternative

Only when the user asks for Docker, or they have Docker and no SDK.

1. Install Docker Desktop if `docker` is missing.
2. From repo root, use Postgres (or MySQL), never the SQL Server compose file on `arm64`:

```bash
docker compose -f postgresql-docker-compose.yml up --build
```

Site: `http://localhost` (port 80). Wizard database host: `nopcommerce_database`. Password: `nopCommerce_db_password` (from the compose file).

## 7. Already running / reinstall

- **Restart only:** `dotnet run` from `src/Presentation/Nop.Web` (or start the existing compose stack).
- **Clean reinstall:** stop the app, drop and recreate the database, delete generated files under `src/Presentation/Nop.Web/App_Data/` (keep the folder; do not delete `Installation/` sample assets you did not generate). Then run again.

## 8. Failures

| Symptom | Fix |
|---|---|
| SDK / `global.json` error | Install .NET 10 SDK; confirm with `dotnet --list-sdks` |
| Postgres connection refused | `brew services start postgresql@16` (or start the Linux/Windows service) |
| Port in use | Find the printed URL or pass `--urls http://localhost:5002` |
| Installer 500 after submit | Check `App_Data/` settings and `psql nopcommerce` |
| Docker SQL Server pull/fail on Mac | Switch to `postgresql-docker-compose.yml` |

## Do not

- Use `docker-compose.yml` (SQL Server 2019) on Apple Silicon
- Commit `App_Data/*.json` data-protection keys or connection strings
- Skip the SDK check and “just run Docker” on a machine that already has a matching SDK
- Claim the site is ready before `dotnet run` is listening or the wizard is done
